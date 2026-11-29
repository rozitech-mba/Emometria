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


def html_to_pdf(html_text: str, path, title: str = "Emometria") -> Path:
    _ensure_app()
    from PySide6.QtCore import QMarginsF, QSizeF
    from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter, QTextDocument
    path = Path(path)
    writer = QPdfWriter(str(path))
    writer.setTitle(title)
    writer.setCreator("Emometria")
    writer.setResolution(96)
    writer.setPageLayout(QPageLayout(QPageSize(QPageSize.A4), QPageLayout.Portrait, QMarginsF(18, 18, 18, 18),
                                     QPageLayout.Millimeter))
    doc = QTextDocument()
    doc.setHtml(html_text)
    _plain_glyphs(doc)
    rect = writer.pageLayout().paintRectPixels(writer.resolution())
    doc.setPageSize(QSizeF(rect.width(), rect.height()))
    doc.print_(writer)
    return path
