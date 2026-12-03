"""Landing + about page tests (M1 increment 7, §3.7 v0.1).

The anonymous home is the landing: instance name/description from site
settings. Entry points live in the header corner alone, not in the landing
intro. /about/ carries the instance info (name, domain, software, version);
every page links to it from the footer.
"""

import pytest
from django.contrib.auth import get_user_model
from django.test import Client

from reeltalk import __version__
from reeltalk.social.models import SiteSettings
from reeltalk.tests.members import member, site_admin
from reeltalk.tests.signup import open_signup

User = get_user_model()


@pytest.fixture
def client():
    return Client()


@pytest.fixture
def admin(db):
    # R12: / is gated behind the setup wizard until a superuser exists.
    return site_admin(localname="admin", password="s3cretpass")


@pytest.mark.django_db
def test_landing_shows_instance_name_and_description(client, admin):
    open_signup()
    site = SiteSettings.get_instance()
    site.name = "My Film Club"
    site.description = "A corner of the fed for frame-by-frame people."
    site.save()

    body = client.get("/").content.decode()
    assert "<h1>My Film Club</h1>" in body
    assert "A corner of the fed for frame-by-frame people." in body
    assert 'href="/signup/"' in body


@pytest.mark.django_db
def test_landing_intro_carries_no_entry_points(client, admin):
    # Owner ruling 2026-12-02: "Sign up to get started, or log in" was cut from
    # the landing intro because the header corner already offers both on every
    # page a stranger reaches. The intro is the instance's name and its two
    # lines of prose and nothing else; the header keeps the doors open.
    open_signup()
    body = client.get("/").content.decode()
    intro = body.split('<div class="landing">')[1].split("</div>")[0]

    assert "Sign up" not in intro
    assert "Log in" not in intro
    assert 'href="/signup/"' not in intro
    assert 'href="/login/"' not in intro

    # Removal closed no door: both routes are still on the page.
    assert 'href="/signup/"' in body
    assert 'href="/login/"' in body


@pytest.mark.django_db
def test_landing_defaults_when_description_empty(client, admin):
    body = client.get("/").content.decode()
    # Default instance name; no description paragraph at all.
    assert "<h1>ReelTalk</h1>" in body
    assert 'class="landing-desc"' not in body


@pytest.mark.django_db
def test_landing_escapes_admin_description(client, admin):
    site = SiteSettings.get_instance()
    site.description = "<script>alert(1)</script>"
    site.save()
    body = client.get("/").content.decode()
    assert "<script>alert(1)</script>" not in body
    assert "&lt;script&gt;" in body


@pytest.mark.django_db
def test_about_page_shows_instance_info(client, admin):
    site = SiteSettings.get_instance()
    site.name = "My Film Club"
    site.save()

    resp = client.get("/about/")
    assert resp.status_code == 200
    body = resp.content.decode()
    assert "My Film Club" in body
    # Domain from settings (pytest env pins it to localhost).
    assert "<dd>localhost</dd>" in body
    # Derived, never a literal: a release bump must not break this file.
    assert f"ReelTalk {__version__}" in body
    assert "AGPL-3.0" in body


@pytest.mark.django_db
def test_footer_links_to_about_on_every_page(client, admin):
    for path in ("/", "/about/", "/login/", "/signup/"):
        body = client.get(path).content.decode()
        assert 'href="/about/"' in body, f"missing footer link on {path}"


@pytest.mark.django_db
def test_logged_in_home_leads_with_the_feed(client, admin):
    # M6 artwork C (R64): the wordmark lives in the header, so the signed-in
    # home opens on the "Now Playing" feed instead of the landing intro.
    member(localname="alice", password="s3cretpass")
    assert client.login(username="alice", password="s3cretpass")
    body = client.get("/").content.decode()
    assert "Now Playing" in body
    assert 'class="feed"' in body
