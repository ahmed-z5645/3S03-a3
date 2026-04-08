import pytest
from playwright.sync_api import sync_playwright, expect

URL = "https://the-internet.herokuapp.com/dynamic_loading/2"
# Run with:  pytest test_herokuapp_dynamic_loading.py -v

@pytest.fixture
def page():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context().new_page()
        yield pg
        b.close()


def test_initial_state_target_hidden(page):
    page.goto(URL)
    # #finish is not in the DOM until after load
    expect(page.locator("#finish")).to_have_count(0)
    expect(page.locator("#start button")).to_be_visible()


def test_loader_appears_on_click(page):
    page.goto(URL)
    page.click("#start button")
    expect(page.locator("#loading")).to_be_visible()


def test_target_text_after_load(page):
    page.goto(URL)
    page.click("#start button")
    expect(page.locator("#finish h4")).to_have_text("Hello World!", timeout=10_000)


def test_loader_disappears_after_load(page):
    page.goto(URL)
    page.click("#start button")
    expect(page.locator("#finish h4")).to_be_visible(timeout=10_000)
    expect(page.locator("#loading")).to_be_hidden()


def test_page_reload_resets_state(page):
    page.goto(URL)
    page.click("#start button")
    expect(page.locator("#finish h4")).to_be_visible(timeout=10_000)
    page.reload()
    expect(page.locator("#finish")).to_have_count(0)
    expect(page.locator("#start button")).to_be_visible()
