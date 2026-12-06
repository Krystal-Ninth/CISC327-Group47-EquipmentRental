import pytest
from datetime import date
from playwright.sync_api import Page, expect, Browser 

@pytest.fixture(scope="function")
def page(browser: Browser):
    context = browser.new_context(record_video_dir="tests/e2e/videos/")
    page = context.new_page()
    yield page
    context.close()

# --- WORKFLOW 1: SUCCESS CASE ---
# Check out and return equipment, verifying the return date and available stock.
def test_checkout_and_return_equipment_success(page: Page):
    # Creates an equipment item and a renter profile 
    page.goto("http://localhost:5000/ui/equipment")
    page.fill('input[name="name"]', "Kayak")
    page.fill('input[name="category"]', "Water")
    page.fill('input[name="total_units"]', "5")
    page.click("button[type='submit']")
    
    page.goto("http://localhost:5000/ui/renters")
    page.fill('input[name="name"]', "Renter A")
    page.fill('input[name="email"]', "renterA@example.com")
    page.click("button[type='submit']")

    # Goes to to rentals page to checkout 
    page.goto("http://localhost:5000/ui/rentals")
    
    # Fills out the form 
    page.fill('input[name="equipment_id"]', "1")
    page.fill('input[name="renter_id"]', "1")
    page.click("button[type='submit']")
    
    # Verifys checkout succeeded
    expect(page.locator("table")).to_contain_text("2026-12-06")
    
    # Verifys stock decreased by checking the equipment page
    page.goto("http://localhost:5000/ui/equipment")
    expect(page.locator("table")).to_contain_text("5 4") 

    # Goes back to rentals and returns the equipment
    page.goto("http://localhost:5000/ui/rentals")
    page.click("button:has-text('Return')") 

    # Verifys the return date 
    today_str = date.today().strftime("%Y-%m-%d")
    expect(page.locator("table")).to_contain_text(today_str)
    
    # Verifys the stock successfully returned back to 5
    page.goto("http://localhost:5000/ui/equipment")
    expect(page.locator("table")).to_contain_text("5 5")


# --- WORKFLOW 2: ERROR / BOUNDARY CASE ---
# Submits a renter with an invalid email and verifys HTML5 validation prevents it.
def test_renter_invalid_email_validation(page: Page):
    # Goes to renters page
    page.goto("http://localhost:5000/ui/renters")
    
    # Fills out the form with a bad email string and submits the form
    page.fill('input[name="name"]', "Bad Email renter")
    page.fill('input[name="email"]', "invalid-email") 
    page.click("button[type='submit']")
    
    # Verifys browser-level HTML5 form validation blocked it
    is_valid = page.eval_on_selector('input[name="email"]', "el => el.checkValidity()")
    assert is_valid is False