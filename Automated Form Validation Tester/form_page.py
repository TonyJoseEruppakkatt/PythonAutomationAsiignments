
from pathlib import Path


class RegistrationPage:

    def __init__(self, page):
        self.page = page

        html_path = Path(__file__).parent / "registration.html"

        self.url = html_path.resolve().as_uri()

    def open_form(self):
        self.page.goto(self.url)

    def fill_form(self, data):

        self.page.locator("#full_name").fill(data["name"])

        self.page.locator("#email").fill(data["email"])

        self.page.locator("#password").fill(data["password"])

        self.page.locator("#confirm_password").fill(
            data["confirm_password"]
        )

        self.page.locator("#phone").fill(data["phone"])

    def submit_form(self):

        self.page.locator(
            "button[type='submit']"
        ).click()

    def get_message(self, selector):

        return self.page.locator(selector).inner_text()

    def is_success_displayed(self):

        return self.page.locator("#success").inner_text() != ""
