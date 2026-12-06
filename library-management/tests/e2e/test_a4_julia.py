import re
import uuid

from playwright.sync_api import Page, expect

BASE = "http://127.0.0.1:5000"  # same address for local

def unique(prefix):
    return f"{prefix}-{uuid.uuid4().hex[:8]}"

# add a book through the form and return its ID then read from the table
def add_book(page: Page, title: str) -> str:
    page.goto(f"{BASE}/ui/books")
    page.fill("input[name=title]", title)
    page.fill("input[name=author]", "Test Author")
    page.fill("input[name=isbn]", "978-0132350884")
    page.fill("input[name=total_copies]", "2")
    page.locator("form:has(input[name=title]) button").click()
    row = page.locator("tr", has_text=title)
    expect(row).to_have_count(1)
    return row.locator("td").first.inner_text().strip()

# add a member through the form and return their ID, read from the table
def add_member(page: Page, name: str) -> str:
    page.goto(f"{BASE}/ui/members")
    page.fill("input[name=name]", name)
    page.fill("input[name=email]", f"{name.lower()}@example.com")
    page.locator("form:has(input[name=email]) button").click()
    row = page.locator("tr", has_text=name)
    expect(row).to_have_count(1)
    return row.locator("td").first.inner_text().strip()

# SUCCESS: successfully add a book and member, check out the book, then return it
def test_checkout_and_return_book_updates_loan(page: Page):
    book_id = add_book(page, unique("Book"))
    member_id = add_member(page, unique("Member"))

    # check out through the form
    page.goto(f"{BASE}/ui/loans")
    page.fill("input[name=book_id]", book_id)
    page.fill("input[name=member_id]", member_id)
    page.locator("form:has(input[name=book_id]) button").click()
    expect(page).to_have_url(re.compile(r"/ui/loans$"))

    # this loan's row: new book ID, so exactly one match
    loan_row = (
        page.locator("tr")
        .filter(has=page.get_by_role("cell", name=book_id, exact=True))
        .filter(has=page.get_by_role("cell", name=member_id, exact=True))
    )
    expect(loan_row).to_have_count(1)
    expect(loan_row.locator("td").nth(5)).to_have_text("-")   # not returned yet
    expect(loan_row.get_by_role("button", name="Return")).to_have_count(1)

    # return it
    loan_row.get_by_role("button", name="Return").click()
    expect(page).to_have_url(re.compile(r"/ui/loans$"))

    # return date is now a real date and the Return button is gone
    expect(loan_row.locator("td").nth(5)).to_have_text(re.compile(r"^\d{4}-\d{2}-\d{2}$"))
    expect(loan_row.get_by_role("button", name="Return")).to_have_count(0)

# BOUNDARY: submitting the checkout form with nothing filled in creates no loan
def test_empty_checkout_form_is_blocked(page: Page):
    page.goto(f"{BASE}/ui/loans")
    rows_before = page.locator("table tr").count()

    page.locator("form:has(input[name=book_id]) button").click()

    # the browser's required-field check stops the submit
    expect(page).to_have_url(re.compile(r"/ui/loans$"))
    expect(page.locator("input[name=book_id]:invalid")).to_have_count(1)
    expect(page.locator("input[name=member_id]:invalid")).to_have_count(1)
    expect(page.locator("table tr")).to_have_count(rows_before)