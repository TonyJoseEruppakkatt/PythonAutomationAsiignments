
from playwright.sync_api import sync_playwright
from form_page import RegistrationPage


def execute_tests(test_cases):

    results = []

    with sync_playwright() as playwright:

        browser = playwright.chromium.launch(headless=True)

        page = browser.new_page()

        registration = RegistrationPage(page)

        for test in test_cases:

            print("\nRunning:", test["test_id"],
                  "-", test["test_name"])

            try:

                # Open registration form
                registration.open_form()

                # Enter test data
                registration.fill_form(test["data"])

                # Submit form
                registration.submit_form()

                # Get actual validation message
                actual_message = registration.get_message(
                    test["expected_selector"]
                )

                # Check expected message
                message_correct = (
                    actual_message == test["expected_message"]
                )

                # Check successful registration
                success_displayed = (
                    registration.is_success_displayed()
                )

                if test["expected_success"]:

                    submission_correct = success_displayed

                else:

                    submission_correct = not success_displayed

                # Final result
                if message_correct and submission_correct:

                    status = "PASS"

                else:

                    status = "FAIL"

                result = {
                    "test_id": test["test_id"],
                    "test_name": test["test_name"],
                    "expected_result": test["expected_message"],
                    "actual_result": actual_message,
                    "submission_prevented": (
                        not success_displayed
                        if not test["expected_success"]
                        else False
                    ),
                    "status": status
                }

                results.append(result)

                print("Expected:", test["expected_message"])
                print("Actual:", actual_message)
                print("Status:", status)

            except Exception as error:

                results.append({
                    "test_id": test["test_id"],
                    "test_name": test["test_name"],
                    "expected_result": test["expected_message"],
                    "actual_result": str(error),
                    "submission_prevented": "Unknown",
                    "status": "FAIL"
                })

                print("Test Error:", error)
                print("Status: FAIL")

        browser.close()

    return results
