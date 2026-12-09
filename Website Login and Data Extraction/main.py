
from playwright.sync_api import sync_playwright

from pathlib import Path

from config import WEBSITE_URL, USERNAME, PASSWORD

from login import check_existing_session, login_user

from extractor import extract_reports, save_reports


# Project paths
BASE_DIR = Path(__file__).resolve().parent

BROWSER_DATA = BASE_DIR / "browser_data"

AUTH_FILE = BROWSER_DATA / "auth_state.json"


def main():

    print("=" * 55)
    print(" WEBSITE LOGIN AND DATA EXTRACTION ")
    print("=" * 55)

    # Create browser data folder
    BROWSER_DATA.mkdir(exist_ok=True)

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        context = None

        try:

            # Check whether saved authentication exists
            if AUTH_FILE.exists():

                print("Saved authentication found.")

                context = browser.new_context(
                    storage_state=str(AUTH_FILE)
                )

                page = context.new_page()

                # Check whether session is still valid
                authenticated = check_existing_session(page)

                if not authenticated:

                    print("Creating a fresh browser session...")

                    context.close()

                    AUTH_FILE.unlink(missing_ok=True)

                    context = browser.new_context()

                    page = context.new_page()

            else:

                print("No saved authentication found.")

                context = browser.new_context()

                page = context.new_page()

                authenticated = False

            # Login only when session is invalid
            if not authenticated:

                authenticated = login_user(
                    page,
                    WEBSITE_URL,
                    USERNAME,
                    PASSWORD
                )

                if not authenticated:

                    print("Stopping application.")

                    return

                # Save authentication state
                context.storage_state(
                    path=str(AUTH_FILE)
                )

                print("Browser session saved successfully!")

            else:

                print("Reusing existing browser session!")

            # Extract product information
            data = extract_reports(page)

            # Save CSV and Excel
            save_reports(data)

            print("Total records extracted:", len(data))

            print("Session is preserved for next execution.")

        except Exception as e:

            print("Application error:", e)

        finally:

            if context:

                context.close()

            browser.close()

            print("Browser closed.")

            print("=" * 55)
            print("APPLICATION COMPLETED")
            print("=" * 55)


if __name__ == "__main__":
    main()
