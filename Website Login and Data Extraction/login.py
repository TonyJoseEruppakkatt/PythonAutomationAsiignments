
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


def check_existing_session(page):

    print("Checking existing browser session...")

    try:

        page.goto(
            "https://www.saucedemo.com/inventory.html"
        )

        # Check whether dashboard is accessible
        page.locator(".inventory_list").wait_for(
            state="visible",
            timeout=7000
        )

        print("Existing session is valid!")
        return True

    except PlaywrightTimeoutError:

        print("Saved session is expired or invalid.")
        return False


def login_user(page, website_url, username, password):

    print("Performing fresh login...")

    page.goto(website_url)

    page.locator("#user-name").fill(username)

    page.locator("#password").fill(password)

    page.locator("#login-button").click()

    try:

        page.wait_for_url(
            "**/inventory.html",
            timeout=10000
        )

        page.locator(".inventory_list").wait_for(
            state="visible",
            timeout=10000
        )

        print("Login successful!")

        return True

    except PlaywrightTimeoutError:

        error = page.locator("[data-test='error']")

        if error.is_visible():
            print("Login failed:", error.inner_text())
        else:
            print("Login failed or dashboard did not load.")

        return False


def logout_user(page):

    print("Logging out...")

    try:

        page.locator("#react-burger-menu-btn").click()

        page.locator("#logout_sidebar_link").click()

        page.locator("#login-button").wait_for(
            state="visible",
            timeout=10000
        )

        print("Logged out successfully!")

    except PlaywrightTimeoutError:

        print("Logout could not be completed.")
