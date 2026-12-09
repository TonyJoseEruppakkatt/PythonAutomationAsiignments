from playwright.sync_api import sync_playwright

from config import WEBSITE_URL, USERNAME, PASSWORD

from login import login_user, logout_user

from extractor import extract_reports, save_reports


def main():

    print("=" * 50)
    print(" WEBSITE LOGIN AND DATA EXTRACTION ")
    print("=" * 50)

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        context = browser.new_context()

        page = context.new_page()

        authenticated = False

        try:

            # Step 1: Login
            authenticated = login_user(
                page,
                WEBSITE_URL,
                USERNAME,
                PASSWORD
            )

            if not authenticated:

                print("Stopping application.")

                return

            # Step 2: Extract reports
            data = extract_reports(page)

            # Step 3: Save reports
            save_reports(data)

            print("Total records extracted:", len(data))

        except Exception as e:

            print("Application error:", e)

        finally:

            # Step 4: Logout if authenticated
            if authenticated:

                logout_user(page)

            # Step 5: Close browser
            context.close()

            browser.close()

            print("Browser closed.")

            print("=" * 50)
            print("APPLICATION COMPLETED")
            print("=" * 50)


if __name__ == "__main__":
    main()