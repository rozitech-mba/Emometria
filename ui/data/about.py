"""About screen and citation text (specification Sections 6.6 and 6.7).

Text comes from __about__.py and CITATION.cff (house standard Section 7 and the two
registrations); nothing new is claimed.
Dashes inside the source strings are rendered as commas and colons, because the
interface uses no em or en dashes (Section 7 rule 7).
"""

from __future__ import annotations

import re
from pathlib import Path

import yaml

import __about__ as A
from ui.data import APP_DIR


def no_dashes(text: str) -> str:
    text = re.sub("\\s+[\u2014\u2013]\\s+", ", ", text)
    return text.replace("\u2014", ", ").replace("\u2013", "-")


def name_meaning() -> dict:
    """Parts of NAME_MEANING for the About band: the Greek meaning and the purpose."""
    s = A.NAME_MEANING
    greek = re.search(r"\('([^']+)'\)", s)
    purpose = s.split("purpose:", 1)[1].strip() if "purpose:" in s else no_dashes(s)
    return {"first": "emotion", "second": "metria",
            "meaning": greek.group(1) if greek else "measurement", "purpose": purpose,
            "sentence": f'Greek for "{greek.group(1) if greek else "measurement"}": {purpose}'}


def academic_context() -> dict:
    """Split ACADEMIC_CONTEXT into the lead, the dissertation title and the institution line."""
    s = A.ACADEMIC_CONTEXT
    m = re.match(r"(.*?)'(.+)'\s*\((.+)\)\.?$", s)
    if not m:
        return {"lead": no_dashes(s), "title": "", "institution": ""}
    return {"lead": m.group(1).strip(), "title": m.group(2), "institution": m.group(3)}


def citation_data(path: Path = APP_DIR / "CITATION.cff") -> dict:
    return yaml.safe_load(Path(path).read_text(encoding="utf-8")) if Path(path).is_file() else {}


def citation() -> str:
    """The one citation of About, Export and README.pdf (B5).

    Authors, title and the year of date-released from CITATION.cff; the version from the package version
    (__about__.VERSION), never the version field of CITATION.cff. It ends after the repository URL until a software
    DOI exists; the DOI is then set in one place, the doi field of CITATION.cff (release item C2), and About,
    Export, the reports and README.pdf carry it.
    """
    c = citation_data()
    authors = c.get("authors") or [{"family-names": A.AUTHOR.split()[-1], "given-names": A.AUTHOR.split()[0]}]
    names = ", ".join(f"{a['family-names']}, {a['given-names'][0]}." for a in authors)
    title = c.get("title", A.APP_NAME)
    year = str(c.get("date-released", ""))[:4]      # CFF 1.2.0 has no top-level year (W1_015)
    doi = c.get("doi")
    out = f"{names} ({year}). {title} (version {A.VERSION}) [Software]. {c.get('repository-code', A.REPOSITORY)}"
    return out + (f". https://doi.org/{doi}" if doi else "")


def benchmark_citation() -> str:
    for ref in citation_data().get("references", []):
        if ref.get("type") == "conference-paper":
            authors = ref.get("authors", [])
            first = authors[0]["family-names"] if authors else ""
            return (f"{first} et al. ({ref.get('year')}). {' '.join(str(ref.get('title', '')).split())}. "
                    f"https://doi.org/{ref.get('doi')}")
    return A.BENCHMARK_CREDIT


def glance(results_dir, data_dir) -> list:
    """Four figures at a glance: contexts, scenarios per context, emotion labels, archived predictions.

    B7: a figure is a number or a short name, never a sentence. Without the archive the last tile reads
    "Study 1 archive" with the muted line "not on this computer" (the page adds a link to choose the folder).
    Each item is (figure, caption, missing).
    """
    from run_experiment import CULTURES, VALID_EMOTIONS
    from ui.data.runs import data_counts
    from ui.data.study1 import archive_size, model_folders
    counts = sorted(set(data_counts(data_dir).values()))
    preds = archive_size(results_dir)["predictions"] if model_folders(results_dir) else None
    out = [(f"{len(CULTURES)}", "cultural contexts", False)]
    if counts:
        out.append((f"{counts[0]:,}" if len(counts) == 1 else f"{counts[0]:,} to {counts[-1]:,}",
                    "scenarios per context", False))
    else:
        out.append(("Scenarios", "not on this computer", True))
    out.append((f"{len(VALID_EMOTIONS)}", "emotion labels", False))
    out.append((f"{preds:,}", "archived predictions, Study 1", False) if preds else
               ("Study 1 archive", "not on this computer", True))
    return out
