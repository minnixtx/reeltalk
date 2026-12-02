"""The post page's Edit and Delete wear the row's icon-plus-label voice.

The owner's pass of 2026-12-02 (mockup ``new-buttons.png``): each control is
the owner's own glyph beside a sentence-case label in the same ink — cream
pencil + cream "Edit", coral bin + coral "Delete" — and a thin ``--line`` rule
seams the author's pair off from the reader's controls on the post page. The
same voice then went everywhere the author's own Edit/Delete appear: a reply
row in a thread and your own review row on the film page, one shared rule set
rather than three that can drift.

Source guards, like the other CSS pins in this suite (``_decl`` is the same
shape as ``test_settings_button_space.py``). What they protect is the pairing:
each label's colour is only "the same ink as its icon" while the CSS variable
and the SVG stroke still name one hex, so both sides of each pair are asserted
together. The render guards then pin the markup the row is made of: the wrapper
that carries the divider exists exactly when at least one author control does,
so the line can never stand beside an empty half.
"""

import re
from pathlib import Path

import pytest
from django.test import Client

from reeltalk.core.models import Film, Status
from reeltalk.tests.members import member

REPO_ROOT = Path(__file__).resolve().parents[2]
CSS_PATH = REPO_ROOT / "reeltalk" / "social" / "static" / "css" / "reeltalk.css"
IMAGES = REPO_ROOT / "reeltalk" / "social" / "static" / "images"
TEMPLATE = (
    REPO_ROOT / "reeltalk" / "core" / "templates" / "core" / "status" / "detail.html"
)

# Comments stripped once, up front: they sit between a selector and its brace
# and carry quoted CSS of their own.
CSS = re.sub(r"/\*.*?\*/", "", CSS_PATH.read_text(), flags=re.S)
TEMPLATE_SRC = TEMPLATE.read_text()


def _decl(selector: str, prop: str) -> str:
    """The first ``prop`` declared by the exact ``selector`` rule."""
    for match in re.finditer(r"([^{}]+)\{([^{}]*)\}", CSS):
        selectors = [re.sub(r"\s+", " ", s.strip()) for s in match.group(1).split(",")]
        if selector not in selectors:
            continue
        for part in match.group(2).split(";"):
            name, _, value = part.partition(":")
            if name.strip() == prop:
                return value.strip()
    raise AssertionError(f"no {prop!r} in the {selector!r} rule")


def _root_var(name: str) -> str:
    """The hex ``:root`` assigns to a custom property."""
    root = re.search(r":root\s*\{([^{}]*)\}", CSS).group(1)
    match = re.search(rf"--{name}:\s*(#[0-9a-f]{{6}})", root)
    assert match is not None, f"--{name} is not a hex in :root"
    return match.group(1)


def _svg_stroke(filename: str) -> str:
    svg = (IMAGES / filename).read_text()
    match = re.search(r'stroke="(#[0-9a-f]{6})"', svg)
    assert match is not None, f"{filename} carries no hex stroke"
    return match.group(1)


# --- the ink pairs ------------------------------------------------------------


def test_the_edit_label_and_glyph_are_one_cream():
    """The label paints the site's established cream and the owner's pencil was
    moved onto that same hex — the two halves of the pair cannot drift. One
    rule dresses the Edit link on the post page and on a reply row alike."""
    assert _decl("a.review-edit-link", "color") == "var(--cream)"
    assert _decl("a.reply-edit-link", "color") == "var(--cream)"
    assert _svg_stroke("edit-icon.svg") == _root_var("cream")


def test_the_delete_label_and_glyph_are_one_coral():
    """The coral is the muted link red the owner's mockup carries: the bin file
    is their artwork byte for byte and the label repeats its stroke. One rule
    dresses every author delete submit: the post page, a reply row, and the
    review row on the film page."""
    assert _decl(".inline button.delete-submit", "color") == "var(--coral)"
    assert _svg_stroke("delete-icon.svg") == _root_var("coral")


def test_the_divider_is_the_pages_own_line():
    assert _decl(".status-post .author-controls", "border-left") == (
        "1px solid var(--line)"
    )


def test_the_delete_form_is_a_flex_form_not_a_baseline_box():
    """The owner's uneven.png (2026-12-02): as an inline box the form carried a
    baseline strut under the button and rode the Delete pair 3.4px above the
    Edit pair. The flex form wraps the button exactly; drop this and the row
    is visibly crooked again. Both form families are in scope — the post page's
    ``status-delete`` and the reply/film-page ``review-delete``."""
    assert _decl(".inline.status-delete", "display") == "flex"
    assert _decl(".inline.review-delete", "display") == "flex"


# --- the markup ---------------------------------------------------------------


@pytest.fixture
def alice(db):
    return member(localname="alice", password="s3cretpass")


@pytest.fixture
def bob(db):
    return member(localname="bob", password="s3cretpass")


@pytest.fixture
def dune(db):
    return Film.objects.create(title="Dune", year=2021)


def _review(user, film):
    return Status.objects.create(
        user=user,
        film=film,
        status_type=Status.Type.REVIEW,
        rating="4.5",
        content="<p>Spice must be reviewed.</p>",
        raw_content="Spice must be reviewed.",
    )


def _login(localname: str) -> Client:
    client = Client()
    assert client.login(username=localname, password="s3cretpass")
    return client


def _body(client: Client, url: str) -> str:
    resp = client.get(url)
    assert resp.status_code == 200
    return resp.content.decode()


@pytest.mark.django_db
def test_the_edit_link_carries_the_pencil_and_the_word(alice, dune):
    row = _review(alice, dune)
    body = _body(_login("alice"), f"/status/{row.pk}/")
    link = re.search(
        r'<a class="review-edit-link" href="[^"]+">(.*?)</a>', body, re.S
    ).group(1)
    assert 'class="ctl-icon ctl-icon-edit"' in link
    assert link.rstrip().endswith("Edit")


@pytest.mark.django_db
def test_the_delete_button_carries_the_bin_and_the_word(alice, dune):
    row = _review(alice, dune)
    body = _body(_login("alice"), f"/status/{row.pk}/")
    button = re.search(
        r'<button type="submit"[^>]*>(.*?)</button>',
        re.search(r'class="inline status-delete">(.*?)</form>', body, re.S).group(1),
        re.S,
    ).group(1)
    assert 'class="ctl-icon ctl-icon-delete"' in button
    assert button.rstrip().endswith("Delete")
    # The red plate is gone, not merely re-coloured: the submit carries none of
    # the dress-up classes the old button wore.
    assert "btn-danger" not in button and "cinema-button" not in button


@pytest.mark.django_db
def test_the_divider_wrapper_stands_only_with_an_author_control(alice, bob, dune):
    mine = _review(alice, dune)
    assert 'class="author-controls"' in _body(_login("alice"), f"/status/{mine.pk}/")
    # A reader with neither control gets no seam out of nowhere: bob on alice's
    # post may neither edit nor delete it.
    assert 'class="author-controls"' not in _body(_login("bob"), f"/status/{mine.pk}/")


@pytest.mark.django_db
def test_a_reply_row_wears_the_same_pair(alice, bob, dune):
    """The reply row's Edit/Delete are the same author's own controls, so they
    wear the same voice: pencil + cream Edit, bin + coral Delete, no plate."""
    from reeltalk.core.models import add_reply

    post = _review(bob, dune)
    add_reply(alice, post, content="<p>Agreed.</p>", raw_content="Agreed.")
    row = re.search(
        r'class="review reply-row">(.*?)</li>',
        _body(_login("alice"), f"/status/{post.pk}/"),
        re.S,
    ).group(1)
    assert 'class="ctl-icon ctl-icon-edit"' in row
    assert 'class="ctl-icon ctl-icon-delete"' in row
    assert "btn-danger" not in row


@pytest.mark.django_db
def test_the_film_page_review_row_wears_the_bin(alice, bob, dune):
    """Your own review row on the film page drops its bordered Delete plate for
    the coral bin-and-label, same as everywhere else the author deletes."""
    _review(alice, dune)
    body = _body(_login("alice"), f"/film/{dune.pk}/")
    form = re.search(r'class="inline review-delete">(.*?)</form>', body, re.S).group(1)
    assert 'class="ctl-icon ctl-icon-delete"' in form
    assert "cinema-button" not in form


@pytest.mark.django_db
def test_the_wrapper_keeps_the_door_and_the_class_the_tests_key_on(alice, dune):
    """The I3 door pins read ``class="review-edit-link" href=`` and the I1 pins
    read ``class="inline status-delete"`` — the restyle may not move either
    string into an attribute the regexes no longer see."""
    row = _review(alice, dune)
    body = _body(_login("alice"), f"/status/{row.pk}/")
    assert 'class="review-edit-link" href=' in body
    assert 'class="inline status-delete"' in body
    assert "btn btn-danger cinema-button" not in TEMPLATE_SRC
