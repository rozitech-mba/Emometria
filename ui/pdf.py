"""PDF files with Qt (QTextDocument and QPdfWriter), as the specification asks (Section 6.6).

Works inside the application and from the command line: without a running Qt
application, an offscreen QGuiApplication is created for the duration.
"""

from __future__ import annotations

import os
from pathlib import Path


def _ensure_app():
    from PySide6.QtGui import QGuiApplication
    app = QGuiApplication.instance()
    if app is None:
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
        app = QGuiApplication(["emometria-pdf"])
    from ui import theme
    if not any(theme.fonts_loaded().values()):
        theme.load_fonts()
    return app


def _plain_glyphs(doc) -> None:
    """Turn off Inter's contextual and case alternates for the whole document.

    With them on, hyphens and brackets next to digits or capitals are drawn with alternate glyphs that the PDF maps
    to private code points, so text copied from the PDF (an ORCID iD, a year in brackets) comes out wrong. Only
    the two features are changed; families, sizes and weights stay as the HTML sets them.
    """
    from PySide6.QtGui import QFont, QTextCharFormat, QTextCursor
    f = QFont()
    for tag in ("calt", "case"):
        f.setFeature(QFont.Tag(tag), 0)
    cf = QTextCharFormat()
    cf.setFont(f, QTextCharFormat.FontPropertiesSpecifiedOnly)
    cur = QTextCursor(doc)
    cur.select(QTextCursor.Document)
    cur.mergeCharFormat(cf)


def html_to_pdf(html_text: str, path, title: str = "Emometria", footer: str = None, author: str = None) -> Path:
    """A4 PDF with the author in the metadata and, on every page, a footer: version, study, date, page x of y."""
    _ensure_app()
    from PySide6.QtCore import QMarginsF, QRectF, QSizeF, Qt
    from PySide6.QtGui import QColor, QPageLayout, QPageSize, QPainter, QPdfWriter, QTextDocument
    from ui import theme, tokens as T
    from ui.data import identity as I
    path = Path(path)
    writer = QPdfWriter(str(path))
    writer.setTitle(title)
    writer.setCreator("Emometria")
    writer.setAuthor(author or I.AUTHOR)
    writer.setResolution(96)
    writer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(18, 16, 18, 16),
                                     QPageLayout.Millimeter))
    doc = QTextDocument()
    doc.setHtml(html_text)
    _plain_glyphs(doc)
    rect = writer.pageLayout().paintRectPixels(writer.resolution())
    foot_h = 28
    body = QSizeF(rect.width(), rect.height() - foot_h)
    doc.setPageSize(body)
    pages = doc.pageCount()
    footer = footer or "Emometria"
    painter = QPainter(writer)
    font = theme.font("sans", 8)
    from PySide6.QtGui import QFont
    for tag in ("calt", "case"):                      # the footer copies out as written (see _plain_glyphs)
        font.setFeature(QFont.Tag(tag), 0)
    for i in range(pages):
        if i:
            writer.newPage()
        painter.save()
        painter.translate(0, -i * body.height())
        doc.drawContents(painter, QRectF(0, i * body.height(), body.width(), body.height()))
        painter.restore()
        painter.setFont(font)
        painter.setPen(QColor(T.MUTED))
        painter.drawText(QRectF(0, rect.height() - foot_h + 8, rect.width(), foot_h - 8),
                         Qt.AlignHCenter | Qt.AlignVCenter, f"{footer}, page {i + 1} of {pages}")
    painter.end()
    return path
