import re
import pytest
from playwright.sync_api import sync_playwright, expect

# Run with:  pytest test_herokuapp_login.py -v

BASE = "https://the-internet.herokuapp.com/login"
GOOD_USER = "tomsmith"
GOOD_PASS = "SuperSecretPassword!"


@pytest.fixture
def page():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context()
        pg = ctx.new_page()
        yield pg
        browser.close()


def login(page, user, pw):
    page.goto(BASE)
    page.fill("#username", user)
    page.fill("#password", pw)
    page.click("button[type=submit]")


def test_successful_login(page):
    login(page, GOOD_USER, GOOD_PASS)
    expect(page).to_have_url(re.compile(r"/secure"))
    expect(page.locator("#flash")).to_contain_text("You logged into a secure area")


def test_wrong_username(page):
    login(page, "not_a_user", GOOD_PASS)
    expect(page.locator("#flash")).to_contain_text("Your username is invalid")
    expect(page).to_have_url(re.compile(r"/login"))


def test_wrong_password(page):
    login(page, GOOD_USER, "wrong")
    expect(page.locator("#flash")).to_contain_text("Your password is invalid")


def test_empty_submission(page):
    login(page, "", "")
    expect(page.locator("#flash")).to_contain_text("Your username is invalid")


def test_logout_roundtrip(page):
    login(page, GOOD_USER, GOOD_PASS)
    page.click("a[href='/logout']")
    expect(page).to_have_url(re.compile(r"/login"))
    expect(page.locator("#flash")).to_contain_text("You logged out of the secure area")


def test_flash_dismissable(page):
    login(page, GOOD_USER, GOOD_PASS)
    page.click(".flash .close")
    expect(page.locator("#flash")).to_have_count(0)


def test_valid_username_empty_password(page):
    login(page, GOOD_USER, "")
    expect(page.locator("#flash")).to_contain_text("Your password is invalid")
    expect(page).to_have_url(re.compile(r"/login"))


def test_session_persists_after_refresh(page):
    login(page, GOOD_USER, GOOD_PASS)
    expect(page).to_have_url(re.compile(r"/secure"))
    page.reload()
    expect(page).to_have_url(re.compile(r"/secure"))
    expect(page.locator("h2")).to_contain_text("Secure Area")
