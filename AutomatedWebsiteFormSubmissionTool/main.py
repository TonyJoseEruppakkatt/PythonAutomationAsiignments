
import csv
import json
import os

from pathlib import Path
from datetime import datetime
from playwright.sync_api import sync_playwright


# --------------------------------
# LOAD CONFIGURATION
# --------------------------------

def load_config():

    with open("config.json", "r") as file:
        return json.load(file)


# --------------------------------
# READ EMPLOYEE DATA
# --------------------------------


def read_employee_data(file_path):

    employees = []

    with open(file_path, "r", newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:

            row = {
                key.strip(): value.strip() if value else ""
                for key, value in row.items()
            }

            employees.append(row)

    print("Total records found:", len(employees))

    return employees



# --------------------------------
# CREATE OUTPUT FOLDERS
# --------------------------------

def create_output_folders():

    Path("output/screenshots").mkdir(
        parents=True,
        exist_ok=True
    )


# --------------------------------
# FILL REGISTRATION FORM
# --------------------------------


def fill_registration_form(page, employee):

    print("Filling registration form...")

    # Wait for the actual form to appear
    page.locator("#firstName").wait_for(
        state="visible"
    )

    # Hide advertisement areas that may interfere
    page.add_style_tag(content="""
        #fixedban, footer, .google-auto-placed {
            display: none !important;
        }
    """)

    # First name
    page.locator("#firstName").fill(
        employee["first_name"]
    )

    # Last name
    page.locator("#lastName").fill(
        employee["last_name"]
    )

    # Email
    page.locator("#userEmail").fill(
        employee["email"]
    )

    # Gender
    gender = employee["gender"]

    if gender == "Male":
        page.locator(
            "label[for='gender-radio-1']"
        ).click()

    elif gender == "Female":
        page.locator(
            "label[for='gender-radio-2']"
        ).click()

    else:
        page.locator(
            "label[for='gender-radio-3']"
        ).click()

    # Mobile number
    page.locator("#userNumber").fill(
        employee["mobile"]
    )

    # Date of birth
    page.locator("#dateOfBirthInput").click()

    page.locator(
        ".react-datepicker__month-select"
    ).select_option(label=employee["dob_month"])

    page.locator(
        ".react-datepicker__year-select"
    ).select_option(label=employee["dob_year"])

    day = str(employee["dob_day"]).zfill(3)

    page.locator(
        f".react-datepicker__day--{day}:not(.react-datepicker__day--outside-month)"
    ).click()

    # Subjects
    page.locator("#subjectsInput").fill(
        employee["subject"]
    )

    page.locator("#subjectsInput").press("Enter")

    # Hobbies
    hobby_map = {
        "Sports": "hobbies-checkbox-1",
        "Reading": "hobbies-checkbox-2",
        "Music": "hobbies-checkbox-3"
    }

    hobby_id = hobby_map[employee["hobby"]]

    page.locator(
        f"label[for='{hobby_id}']"
    ).click()

    # Upload document
    document_path = Path(employee["document"])

    if document_path.exists():

        page.locator("#uploadPicture").set_input_files(
            str(document_path.resolve())
        )

    else:
        print("Document not found:", document_path)

    # Address
    page.locator("#currentAddress").fill(
        employee["address"]
    )

    # State dropdown
    page.locator("#state").click()

    page.get_by_text(
        employee["state"],
        exact=True
    ).last.click()

    # City dropdown
    page.locator("#city").click()

    page.get_by_text(
        employee["city"],
        exact=True
    ).last.click()

    # Scroll to submit button
    page.locator("#submit").scroll_into_view_if_needed()

    print("All form fields filled successfully!")


# --------------------------------
# SUBMIT REGISTRATION FORM
# --------------------------------

def submit_form(page, selectors):

    print("Submitting form...")

    page.locator(selectors["submit"]).click()


# --------------------------------
# VERIFY SUBMISSION
# --------------------------------


def verify_submission(page):

    try:

        page.locator(
            "#example-modal-sizes-title-lg"
        ).wait_for(
            state="visible",
            timeout=15000
        )

        return "Success"

    except Exception:

        return "Failed"


# --------------------------------
# TAKE SCREENSHOT
# --------------------------------

def capture_screenshot(page, employee_name):

    timestamp = datetime.now().strftime(
        "%Y%m%d_%H%M%S"
    )

    filename = (
        f"output/screenshots/"
        f"{employee_name}_{timestamp}.png"
    )

    page.screenshot(
        path=filename,
        full_page=True
    )

    print("Screenshot saved:", filename)


# --------------------------------
# SAVE SUBMISSION RESULT
# --------------------------------



def save_result(employee, status):

    BASE_DIR = Path(__file__).resolve().parent

    file_path = (
        BASE_DIR / "output" / "submission_report.csv"
    )

    file_exists = file_path.exists()

    with open(file_path, "a", newline="") as file:

        writer = csv.writer(file)

        # Create report headers
        if not file_exists:

            writer.writerow([
                "Record ID",
                "Submission Status",
                "Timestamp"
            ])

        # Save submission details
        writer.writerow([
            employee["record_id"],
            status,
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        ])

    print(
        "Report updated for:",
        employee["record_id"]
    )



# --------------------------------
# MAIN PROGRAM
# --------------------------------



def main():

    print("=" * 45)
    print(" AUTOMATED WEBSITE FORM SUBMISSION")
    print("=" * 45)

    BASE_DIR = Path(__file__).resolve().parent

    # Load configuration
    config = load_config()

    # Read multiple employee records
    employees = read_employee_data(
        BASE_DIR / "input" / "employees.csv"
    )

    # Create output folders
    create_output_folders()

    total_records = len(employees)

    success_count = 0
    failed_count = 0
    error_count = 0

    with sync_playwright() as playwright:

        # Launch browser
        browser_type = getattr(
            playwright,
            config["browser"]
        )

        browser = browser_type.launch(
            headless=config["headless"]
        )

        for index, employee in enumerate(employees, start=1):

            record_id = employee["record_id"]

            print("\n" + "=" * 45)

            print(
                f"Processing Record {index}/{total_records}"
            )

            print("Record ID:", record_id)

            page = browser.new_page()

            page.set_default_timeout(
                config["timeout"]
            )

            status = "Error"

            try:

                # Open website
                page.goto(
                    config["website_url"],
                    wait_until="domcontentloaded"
                )

                # Wait for form
                page.locator(
                    "#firstName"
                ).wait_for(state="visible")

                # Fill registration form
                fill_registration_form(
                    page,
                    employee
                )

                print("Form filled successfully!")

                # Screenshot before submission
                screenshot_path = (
                    BASE_DIR / "output" / "screenshots" /
                    f"{record_id}_filled.png"
                )

                page.screenshot(
                    path=str(screenshot_path),
                    full_page=True
                )

                # Submit form
                page.locator("#submit").click()

                print("Form submitted!")

                # Verify submission
                status = verify_submission(page)

                print("Submission status:", status)

                # Screenshot after submission
                screenshot_path = (
                    BASE_DIR / "output" / "screenshots" /
                    f"{record_id}_submitted.png"
                )

                page.screenshot(
                    path=str(screenshot_path),
                    full_page=True
                )

                if status == "Success":
                    success_count += 1

                else:
                    failed_count += 1

            except Exception as error:

                status = "Error"

                error_count += 1

                print("Error:", error)

                try:

                    screenshot_path = (
                        BASE_DIR / "output" / "screenshots" /
                        f"{record_id}_error.png"
                    )

                    page.screenshot(
                        path=str(screenshot_path),
                        full_page=True
                    )

                except Exception:
                    pass

            finally:

                # Save individual record result
                save_result(
                    employee,
                    status
                )

                page.close()

        browser.close()

    # Final summary
    print("\n")
    print("=" * 45)
    print(" FINAL SUBMISSION SUMMARY")
    print("=" * 45)

    print("Total Records :", total_records)
    print("Successful    :", success_count)
    print("Failed        :", failed_count)
    print("Errors        :", error_count)

    print("=" * 45)

    print("Submission report generated!")
    print("Location: output/submission_report.csv")


if __name__ == "__main__":
    main()
