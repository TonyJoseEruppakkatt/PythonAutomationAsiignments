
import requests
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


def extract_with_requests(url, selector, timeout):
    try:
        response = requests.get(
            url,
            timeout=timeout,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0.0.0 Safari/537.36"
            }
        )

        print("HTTP Status:", response.status_code)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        elements = soup.select(selector)

        print("Elements found:", len(elements))

        content = "\n".join(
            element.get_text(" ", strip=True)
            for element in elements
        )

        return content.strip()

    except requests.RequestException as error:
        print("Request error:", error)
        return ""


def extract_with_playwright(url, selector, timeout):
    try:
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page()

            page.goto(url, timeout=timeout * 1000)
            page.wait_for_selector(selector, timeout=timeout * 1000)

            elements = page.locator(selector).all()
            content = "\n".join(
                element.inner_text().strip()
                for element in elements
            )

            browser.close()
            return content.strip()

    except Exception as error:
        print("Playwright error:", error)
        return ""




def fetch_and_extract(
    url,
    selector,
    method="requests",
    timeout=20,
    retries=3
):
    method = method.lower()

    for attempt in range(1, retries + 1):
        print(f"Attempt {attempt}/{retries}")

        if method == "playwright":
            content = extract_with_playwright(
                url,
                selector,
                timeout
            )
        else:
            content = extract_with_requests(
                url,
                selector,
                timeout
            )

        if content:
            return content

        print("Content extraction failed.")

    return ""
