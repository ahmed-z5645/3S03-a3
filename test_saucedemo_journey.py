import re
import pytest
from playwright.sync_api import sync_playwright, expect

# Run with:  pytest test_saucedemo_journey.py -v

BASE = "https://www.saucedemo.com/"


@pytest.fixture
def page():
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_context().new_page()
        yield pg
        b.close()


def login(page, user="standard_user", pw="secret_sauce"):
    page.goto(BASE)
    page.fill("#user-name", user)
    page.fill("#password", pw)
    page.click("#login-button")


def test_full_purchase_happy_path(page):
    login(page)
    expect(page).to_have_url(re.compile(r"/inventory.html"))
    expect(page.locator(".inventory_item")).to_have_count(6)

    # sort low-high and verify
    page.select_option(".product_sort_container", "lohi")
    prices = [
        float(p.inner_text().replace("$", ""))
        for p in page.locator(".inventory_item_price").all()
    ]
    assert prices == sorted(prices), f"prices not sorted: {prices}"

    # add two items
    page.click("#add-to-cart-sauce-labs-backpack")
    page.click("#add-to-cart-sauce-labs-bike-light")
    expect(page.locator(".shopping_cart_badge")).to_have_text("2")

    # remove one
    page.click("#remove-sauce-labs-backpack")
    expect(page.locator(".shopping_cart_badge")).to_have_text("1")

    # go to cart
    page.click(".shopping_cart_link")
    expect(page.locator(".cart_item")).to_have_count(1)
    expect(page.locator(".inventory_item_name")).to_have_text("Sauce Labs Bike Light")

    # checkout
    page.click("#checkout")
    page.fill("#first-name", "Ada")
    page.fill("#last-name", "Lovelace")
    page.fill("#postal-code", "L8S4L8")
    page.click("#continue")

    # overview: subtotal + tax == total
    subtotal = float(
        page.locator(".summary_subtotal_label").inner_text().split("$")[1]
    )
    tax = float(page.locator(".summary_tax_label").inner_text().split("$")[1])
    total = float(page.locator(".summary_total_label").inner_text().split("$")[1])
    assert round(subtotal + tax, 2) == round(total, 2)

    page.click("#finish")
    expect(page.locator(".complete-header")).to_contain_text("Thank you for your order")

    # logout
    page.click("#react-burger-menu-btn")
    page.click("#logout_sidebar_link")
    expect(page).to_have_url(BASE)


def test_locked_out_user_shows_error(page):
    login(page, user="locked_out_user")
    expect(page.locator("[data-test=error]")).to_contain_text("locked out")


def test_checkout_requires_first_name(page):
    login(page)
    page.click("#add-to-cart-sauce-labs-backpack")
    page.click(".shopping_cart_link")
    page.click("#checkout")
    page.click("#continue")
    expect(page.locator("[data-test=error]")).to_contain_text("First Name is required")

def test_cancel_from_checkout_preserves_cart(page):
    login(page)
    page.click("#add-to-cart-sauce-labs-backpack")
    page.click(".shopping_cart_link")
    page.click("#checkout")
    page.click("#cancel")
    expect(page).to_have_url(re.compile(r"/cart.html"))
    expect(page.locator(".cart_item")).to_have_count(1)
