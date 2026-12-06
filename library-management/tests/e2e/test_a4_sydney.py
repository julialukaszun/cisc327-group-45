import uuid # generates unique IDS
from playwright.sync_api import Page, expect


'''
Test code reminder
------------------
1. activate venv
2. in terminal 1: flask --app app run --no-reload        -> no reload stops from restarting when files change
3. in terminal 2: python -m pytest tests/e2e/test_a4_sydney.py -v --headed      -> headed shows the browser window
3.5.  add option --slowmo 500 to end of command to see each step

'''

URL = "http://127.0.0.1:5000"

def test_add_book_success(page: Page): # fresh browser tab for each request
    title = f"Test Book {uuid.uuid4().hex[:6]}" # generates unique book name to not repeat from previous tests

    # Submitting the form
    page.goto(f"{URL}/ui/books")

    page.get_by_label("Title").fill(title)  # finds a form field by visible label text and types value into it
    page.get_by_label("Author").fill("Test Author")
    page.get_by_label("ISBN").fill("123")
    page.get_by_label("Total Copies").fill("1") # 1 is default, but still replaces it

    page.get_by_role("button", name="Add Book").click() # finds role button, text "Add Book" and clicks it

    # Validating the table
    row = page.locator("table tr", has_text=title) # locator = desc of what to find. 
    expect(row).to_be_visible()                    # what we expect to see
   


def test_checkout_nonexistent_book_doesnt_create_loan(page: Page):
    page.goto(f"{URL}/ui/loans")
    rows_before = page.locator("table tr").count()

    page.get_by_label("Book ID").fill("999999")
    page.get_by_label("Member ID").fill("1")
    page.get_by_role("button", name="Check Out").click()
    page.wait_for_load_state()


    expect(page.get_by_label("Book ID")).to_have_value("") # form resets after submitting
    expect(page.get_by_label("Member ID")).to_have_value("")

    expect(page.locator("table tr")).to_have_count(rows_before) # nothing appears in the table
    expect(page.locator("table")).not_to_contain_text("999999")

  
    page.goto(f"{URL}/ui/loans")                                   # nothing in table even after reload
    expect(page.locator("table tr")).to_have_count(rows_before)
    expect(page.locator("table")).not_to_contain_text("999999")