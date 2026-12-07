import pytest
from datetime import date, datetime
from playwright.sync_api import Page, expect, Browser 

@pytest.fixture(scope="function")
def page(browser: Browser):
    context = browser.new_context(record_video_dir="tests/e2e/videos/")
    page = context.new_page()
    yield page
    context.close()

# --- WORKFLOW 1: SUCCESS CASE ---
# Checks out and return equipment, verifying the return date and available stock.
def test_checkout_and_return_equipment_success(page: Page):
    today_str = date.today().strftime("%Y-%m-%d")

    unique_suffix = datetime.now().strftime("%M%S")
    equipment_name = f"Kayak_{unique_suffix}"
    renter_name = f"RenterA_{unique_suffix}"
    renter_email = f"renterA_{unique_suffix}@example.com"

    # Creates an equipment item and a renter profile 
    page.goto("http://localhost:5000/ui/equipment")
    page.fill('input[name="name"]', equipment_name)
    page.fill('input[name="category"]', "Water")
    page.fill('input[name="total_units"]', "5")
    page.locator('form:has(input[name="name"]) button[type="submit"]').click()

    # Extracts the Equipment ID from the table row matching name
    equip_row = page.locator(f"tr:has-text('{equipment_name}')")
    equipment_id = equip_row.locator("td").first.inner_text().strip()
    
    page.goto("http://localhost:5000/ui/renters")
    page.fill('input[name="name"]', renter_name)
    page.fill('input[name="email"]', renter_email)
    page.locator('form:has(input[name="name"]) button[type="submit"]').click()

    # Extracts the Renter ID from the table row matching name
    renter_row = page.locator(f"tr:has-text('{renter_name}')")
    renter_id = renter_row.locator("td").first.inner_text().strip()

    # Goes to to rentals page to checkout 
    page.goto("http://localhost:5000/ui/rentals")
    
    # Fills out the form 
    page.fill('input[name="equipment_id"]', equipment_id)
    page.fill('input[name="renter_id"]', renter_id)
    page.locator('form:has(input[name="equipment_id"]) button[type="submit"]').click()
    
    # Verifys checkout row exists and contains today's checkout date
    rental_row = (
        page.locator("tr")
        .filter(has=page.locator("td").get_by_text(equipment_id, exact=True))
        .filter(has=page.locator("td").get_by_text(renter_id, exact=True))
    )
    expect(rental_row).to_contain_text(today_str)
    
    # Verifys stock decreased by checking the equipment row
    page.goto("http://localhost:5000/ui/equipment")
    specific_equip_row = page.locator(f"tr:has-text('{equipment_name}')")
    expect(specific_equip_row).to_contain_text("5 4")

    # Goes back to rentals and returns the equipment
    page.goto("http://localhost:5000/ui/rentals")
    specific_rental_row = (
        page.locator("tr")
        .filter(has=page.locator("td").get_by_text(equipment_id, exact=True))
        .filter(has=page.locator("td").get_by_text(renter_id, exact=True))
    )
    specific_rental_row.locator("button:has-text('Return')").click()  

    # Verifys the return date 
    expect(specific_rental_row.locator("td").nth(5)).to_have_text(today_str)
    
    # Verifys the stock successfully returned back to 5
    page.goto("http://localhost:5000/ui/equipment")
    specific_equip_row_after = page.locator(f"tr:has-text('{equipment_name}')")
    expect(specific_equip_row_after).to_contain_text("5 5")


# --- WORKFLOW 2: ERROR / BOUNDARY CASE ---
# Submits a renter with an invalid email and verifys HTML5 validation prevents it.
def test_renter_invalid_email_validation(page: Page):
    unique_suffix = datetime.now().strftime("%M%S")
    invalid_renter_name = f"Bad Email Renter {unique_suffix}"

    # Goes to renters page
    page.goto("http://localhost:5000/ui/renters")
    
    # Fills out the form with a bad email string and submits the form
    page.fill('input[name="name"]', invalid_renter_name)
    page.fill('input[name="email"]', "invalid-email") 
    page.locator('form:has(input[name="name"]) button[type="submit"]').click()
    
    # Verifys browser-level HTML5 form validation blocked it
    email_input = page.locator('input[name="email"]')
    is_valid = email_input.evaluate("el => el.checkValidity()")
    assert is_valid is False

    # Checks HTML5 validation error message isn't blank
    validation_message = email_input.evaluate("el => el.validationMessage")
    assert len(validation_message) > 0

    # Reloads page to verify the database was not touched and worker doesn't appear
    page.reload()
    expect(page.locator("table")).not_to_contain_text(invalid_renter_name)