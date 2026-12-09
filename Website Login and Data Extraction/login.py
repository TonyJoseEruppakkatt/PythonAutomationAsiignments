
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


def login_user(page, website_url, username, password):

    print("Opening login page...")

    page.goto(website_url)

    print("Entering login credentials...")

    # Correct SauceDemo username selector
    page.locator("#user-name").fill(username)

    # Correct SauceDemo password selector
    page.locator("#password").fill(password)

    print("Submitting login form...")

    # Correct SauceDemo login button
    page.locator("#login-button").click()

    try:

        # Successful login redirects to inventory page
        page.wait_for_url(
            "**/inventory.html",
            timeout=10000
        )

        # Verify product inventory is visible
        page.locator(".inventory_list").wait_for(
            state="visible",
            timeout=10000
        )

        print("Login successful!")

        return True

    except PlaywrightTimeoutError:

        error_message = page.locator(
            "[data-test='error']"
        )

        if error_message.is_visible():
            print("Login failed:", error_message.inner_text())
        else:
            print("Login failed or dashboard did not load.")

        return False


def logout_user(page):

    print("Logging out...")

    try:

        # Open the navigation menu
        page.locator("#react-burger-menu-btn").click()

        # Click logout
        page.locator("#logout_sidebar_link").click()

        # Verify return to login page
        page.locator("#login-button").wait_for(
            state="visible",
            timeout=10000
        )

        print("Logged out successfully!")

    except PlaywrightTimeoutError:

        print("Logout could not be completed.")
