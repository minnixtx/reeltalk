"""The rail's rank discs take the getting-started disc's paint (2026-12-02).

Owner ruling, read off a screenshot of the anonymous home: the numbers under
Trending Films were a brown disc with a cream ring, while the getting-started
step numbers had already been flattened to the house red in the 2026-11-16
button pass. The two now share one treatment.

A cascade-aware source guard, in the shape of the other CSS pins here
(``test_settings_button_space.py``, ``test_page_measure.py``). ``.trending-rank``
is declared in three separate blocks of a 4,600-line sheet, so reading the first
match would report the block that no longer wins -- exactly the mistake that
memory about override order records. Every rule for a selector is collected in
file order and the last declaration of each property is the one that paints, so
this asserts what the browser resolves rather than that a literal sits somewhere
in the file.

The diameters deliberately differ: the rail keeps its own 27px disc so the row
rhythm does not move. This pins the paint only.
"""

import re
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
CSS_PATH = REPO_ROOT / "reeltalk" / "social" / "static" / "css" / "reeltalk.css"

# Comments stripped once, up front: they sit between a selector and its brace and
# carry quoted CSS of their own, which would break brace matching if left in.
CSS = re.sub(r"/\*.*?\*/", "", CSS_PATH.read_text(), flags=re.S)

# The properties the ruling is about, and the shorthand each one may arrive under.
PROPERTIES = {
    "fill": ("background", "background-color"),
    "ring": ("border", "border-width", "border-style"),
    "ink": ("color",),
}


def _resolved(selector: str) -> dict[str, str]:
    """Every property ``selector`` ends up with, last declaration winning."""
    won: dict[str, str] = {}
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", CSS):
        selectors = [re.sub(r"\s+", " ", s.strip()) for s in match.group(1).split(",")]
        if selector not in selectors:
            continue
        for part in match.group(2).split(";"):
            name, _, value = part.partition(":")
            name, value = name.strip(), value.strip()
            if name:
                won[name] = value
    return won


def _pick(resolved: dict[str, str], candidates: tuple[str, ...]) -> str:
    for prop in candidates:
        if prop in resolved:
            return resolved[prop]
    return ""


def test_rank_disc_matches_the_step_disc():
    """Both discs resolve to the flat brick fill, no ring, cream numeral."""
    for selector in (".trending-rank", ".step-num"):
        resolved = _resolved(selector)
        assert _pick(resolved, PROPERTIES["fill"]) == "var(--red-brick)", selector
        assert _pick(resolved, PROPERTIES["ring"]) == "none", selector
        assert _pick(resolved, PROPERTIES["ink"]) == "var(--cream)", selector


def test_the_brown_disc_is_not_still_in_the_sheet():
    """The retired paint named literally, so it cannot come back unnoticed."""
    resolved = _resolved(".trending-rank")
    assert "#4b3b2c" not in resolved.values()
    assert "#f3e3c7" not in resolved.values()
