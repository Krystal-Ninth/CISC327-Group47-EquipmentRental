from uuid import uuid4

from playwright.sync_api import Page, expect


def test_equipment_can_be_added_and_deleted(page: Page, base_url):
    equipment_name = f"Krystal Kayak {uuid4().hex}"
    equipment_url = f"{base_url or 'http://127.0.0.1:5000'}/ui/equipment"
    page.goto(equipment_url)

    page.get_by_label("Name", exact=True).fill(equipment_name)
    page.get_by_label("Category", exact=True).fill("Water")
    page.get_by_label("Total Units", exact=True).fill("2")
    page.get_by_role("button", name="Add Equipment", exact=True).click()

    equipment_row = page.get_by_role("row").filter(has_text=equipment_name)
    expect(equipment_row).to_have_count(1)
    expect(equipment_row.get_by_role("cell").nth(1)).to_have_text(equipment_name)
    expect(equipment_row.get_by_role("cell").nth(2)).to_have_text("Water")
    expect(equipment_row.get_by_role("cell").nth(3)).to_have_text("2")
    expect(equipment_row.get_by_role("cell").nth(4)).to_have_text("2")

    page.reload()
    expect(equipment_row).to_have_count(1)
    equipment_row.get_by_role("button", name="Delete", exact=True).click()
    expect(equipment_row).to_have_count(0)
    page.reload()
    expect(equipment_row).to_have_count(0)


def test_equipment_with_zero_units_is_rejected(page: Page, base_url):
    equipment_name = f"Krystal Zero Units {uuid4().hex}"
    equipment_url = f"{base_url or 'http://127.0.0.1:5000'}/ui/equipment"
    page.goto(equipment_url)

    page.get_by_label("Name", exact=True).fill(equipment_name)
    page.get_by_label("Category", exact=True).fill("Water")
    total_units = page.get_by_label("Total Units", exact=True)
    total_units.fill("0")
    page.get_by_role("button", name="Add Equipment", exact=True).click()

    expect(total_units).to_be_focused()
    expect(total_units).to_have_value("0")
    assert total_units.evaluate("input => input.validity.rangeUnderflow")
    assert total_units.evaluate("input => input.validationMessage")
    equipment_row = page.get_by_role("row").filter(has_text=equipment_name)
    expect(equipment_row).to_have_count(0)
    page.reload()
    expect(equipment_row).to_have_count(0)
