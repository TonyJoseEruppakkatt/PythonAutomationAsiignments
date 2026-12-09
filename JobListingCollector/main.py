
import asyncio
import json
import logging
import re
from pathlib import Path
from urllib.parse import urljoin

import pandas as pd
from playwright.async_api import async_playwright


# ==========================================
# PROJECT CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

OUTPUT_DIR = BASE_DIR / "output"
SAMPLE_DIR = BASE_DIR / "sample_pages"
LOG_DIR = BASE_DIR / "logs"

CSV_FILE = OUTPUT_DIR / "jobs.csv"
JSON_FILE = OUTPUT_DIR / "jobs.json"

for folder in [OUTPUT_DIR, SAMPLE_DIR, LOG_DIR]:
    folder.mkdir(parents=True, exist_ok=True)


# ==========================================
# LOGGING CONFIGURATION
# ==========================================

logging.basicConfig(
    filename=LOG_DIR / "scraper.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# ==========================================
# SAMPLE HTML GENERATOR
# ==========================================

# These local pages allow students to practise
# Playwright extraction without scraping Naukri.

def create_sample_pages():

    jobs = [
        [
            {
                "title": "Python Developer",
                "company": "ABC Technologies",
                "location": "Bangalore",
                "description": "Python, Django and REST API development.",
                "experience": "2-4 Years",
                "date": "2 days ago",
                "url": "https://example.com/jobs/python-101"
            },
            {
                "title": "Data Analyst",
                "company": "Data Solutions",
                "location": "Chennai",
                "description": "Python, SQL, Power BI and data analysis.",
                "experience": "1-3 Years",
                "date": "1 day ago",
                "url": "https://example.com/jobs/analyst-102"
            },
            {
                "title": "Python Developer",
                "company": "XYZ Software",
                "location": "Kochi",
                "description": "Flask, FastAPI and MySQL development.",
                "experience": "3-5 Years",
                "date": "3 days ago",
                "url": "https://example.com/jobs/python-103"
            }
        ],
        [
            {
                "title": "Machine Learning Engineer",
                "company": "AI Innovations",
                "location": "Bangalore",
                "description": "Machine learning, Python and TensorFlow.",
                "experience": "2-5 Years",
                "date": "Today",
                "url": "https://example.com/jobs/ml-104"
            },
            {
                "title": "Data Analyst",
                "company": "Global Analytics",
                "location": "Kochi",
                "description": "Excel, SQL, Python and reporting.",
                "experience": "0-2 Years",
                "date": "4 days ago",
                "url": "https://example.com/jobs/analyst-105"
            },
            {
                # Duplicate of the first page.
                "title": "Python Developer",
                "company": "ABC Technologies",
                "location": "Bangalore",
                "description": "Python, Django and REST API development.",
                "experience": "2-4 Years",
                "date": "2 days ago",
                "url": "https://example.com/jobs/python-101"
            }
        ]
    ]

    for page_number, page_jobs in enumerate(jobs, start=1):

        cards = ""

        for job in page_jobs:

            cards += f"""
            <div class="job-card">
                <h2 class="job-title">{job['title']}</h2>
                <p class="company">{job['company']}</p>
                <p class="location">{job['location']}</p>
                <p class="description">{job['description']}</p>
                <p class="experience">{job['experience']}</p>
                <p class="date">{job['date']}</p>
                <a class="apply-link" href="{job['url']}">
                    Apply Now
                </a>
            </div>
            """

        next_link = ""

        if page_number < len(jobs):
            next_link = f"""
            <a class="next-page"
               href="page-{page_number + 1}.html">
               Next Page
            </a>
            """

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Sample Job Portal</title>
            <style>
                body {{ font-family: Arial; padding: 20px; }}
                .job-card {{
                    border: 1px solid #ccc;
                    padding: 15px;
                    margin-bottom: 15px;
                }}
            </style>
        </head>
        <body>
            <h1>Job Listings - Page {page_number}</h1>
            {cards}
            {next_link}
        </body>
        </html>
        """

        file_path = SAMPLE_DIR / f"page-{page_number}.html"
        file_path.write_text(html, encoding="utf-8")


# ==========================================
# USER INPUT
# ==========================================

def get_user_input():

    print("\n========== JOB SEARCH FILTERS ==========")

    job_title = input(
        "Enter job title (Enter for all): "
    ).strip().lower()

    location = input(
        "Enter location (Enter for all): "
    ).strip().lower()

    try:
        max_pages = int(
            input("Enter maximum number of pages: ")
        )

        if max_pages < 1:
            print("Invalid number. Using 2 pages.")
            max_pages = 2

    except ValueError:
        print("Invalid input. Using 2 pages.")
        max_pages = 2

    return job_title, location, max_pages


# ==========================================
# HELPER FUNCTION
# ==========================================

async def get_text(locator):

    try:
        return (await locator.first.inner_text()).strip()

    except Exception:
        return ""


# ==========================================
# JOB DATA EXTRACTION
# ==========================================

async def extract_jobs(page):

    collected_jobs = []

    # Find all job cards on the current page.
    job_cards = page.locator(".job-card")

    card_count = await job_cards.count()

    print(f"Jobs found on current page: {card_count}")

    for index in range(card_count):

        card = job_cards.nth(index)

        title = await get_text(
            card.locator(".job-title")
        )

        company = await get_text(
            card.locator(".company")
        )

        location = await get_text(
            card.locator(".location")
        )

        description = await get_text(
            card.locator(".description")
        )

        experience = await get_text(
            card.locator(".experience")
        )

        posting_date = await get_text(
            card.locator(".date")
        )

        application_url = ""

        try:
            application_url = await card.locator(
                "a.apply-link"
            ).get_attribute("href")

            if application_url:
                application_url = urljoin(
                    page.url,
                    application_url
                )

        except Exception:
            pass

        # Ignore cards without a job title.
        if not title:
            continue

        job = {
            "job_title": title,
            "company_name": company,
            "location": location,
            "description": description,
            "experience": experience,
            "posting_date": posting_date,
            "application_url": application_url
        }

        collected_jobs.append(job)

    return collected_jobs


# ==========================================
# FILTER JOBS
# ==========================================

def filter_jobs(jobs, title_filter, location_filter):

    filtered_jobs = []

    for job in jobs:

        title = job["job_title"].lower()
        location = job["location"].lower()

        title_matches = (
            not title_filter
            or title_filter in title
        )

        location_matches = (
            not location_filter
            or location_filter in location
        )

        if title_matches and location_matches:
            filtered_jobs.append(job)

    return filtered_jobs


# ==========================================
# REMOVE DUPLICATES
# ==========================================

def remove_duplicates(jobs):

    unique_jobs = []
    seen_urls = set()

    for job in jobs:

        job_url = job["application_url"].strip()

        # Use the URL as the unique identifier.
        if job_url:

            if job_url in seen_urls:
                continue

            seen_urls.add(job_url)

        else:
            # Fallback when an application URL is missing.
            unique_key = (
                job["job_title"].lower(),
                job["company_name"].lower(),
                job["location"].lower()
            )

            if unique_key in seen_urls:
                continue

            seen_urls.add(unique_key)

        unique_jobs.append(job)

    return unique_jobs


# ==========================================
# PAGINATION HANDLING
# ==========================================

async def collect_all_pages(page, max_pages):

    all_jobs = []

    for page_number in range(1, max_pages + 1):

        print(f"\nCollecting page {page_number}...")

        # Wait for job cards to appear.
        await page.locator(".job-card").first.wait_for(
            state="visible",
            timeout=10000
        )

        page_jobs = await extract_jobs(page)

        all_jobs.extend(page_jobs)

        # Check whether a next-page link exists.
        next_button = page.locator("a.next-page")

        if await next_button.count() == 0:
            print("No more pages available.")
            break

        next_url = await next_button.get_attribute("href")

        if not next_url:
            break

        next_url = urljoin(page.url, next_url)

        # Navigate to the next page.
        await page.goto(
            next_url,
            wait_until="domcontentloaded"
        )

        await page.wait_for_timeout(1000)

    return all_jobs


# ==========================================
# SAVE CSV AND JSON
# ==========================================

def save_jobs(jobs):

    if not jobs:
        print("\nNo jobs available to save.")
        return

    dataframe = pd.DataFrame(jobs)

    dataframe.to_csv(
        CSV_FILE,
        index=False,
        encoding="utf-8-sig"
    )

    with open(
        JSON_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            jobs,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nFiles saved successfully!")


# ==========================================
# DISPLAY SUMMARY
# ==========================================

def display_summary(
    total_collected,
    total_filtered,
    total_duplicates,
    total_saved
):

    print("\n======================================")
    print("         JOB COLLECTION SUMMARY")
    print("======================================")

    print(f"Total jobs collected : {total_collected}")
    print(f"Jobs after filtering : {total_filtered}")
    print(f"Duplicate jobs       : {total_duplicates}")
    print(f"Unique jobs saved    : {total_saved}")

    print("--------------------------------------")

    print(f"CSV file : {CSV_FILE}")
    print(f"JSON file: {JSON_FILE}")

    print("======================================")


# ==========================================
# NAUKRI BROWSER INSPECTION
# ==========================================

async def open_naukri():

    keyword = input(
        "Enter a job title to search on Naukri: "
    ).strip()

    if not keyword:
        print("Job title cannot be empty.")
        return

    # Open Naukri for manual inspection.
    # This mode does not automatically extract listings.
    slug = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")

    search_url = f"https://www.naukri.com/{slug}-jobs"

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(
            headless=False
        )

        page = await browser.new_page()

        print("\nOpening Naukri...")
        await page.goto(
            search_url,
            wait_until="domcontentloaded",
            timeout=60000
        )

        print("\nNaukri is open in your browser.")
        print("Inspect the search page manually.")
        print("Do not automate extraction without permission.")

        input("\nPress Enter here to close the browser...")

        await browser.close()


# ==========================================
# MAIN FUNCTION
# ==========================================

async def main():

    print("=" * 45)
    print("       JOB LISTING COLLECTOR")
    print("=" * 45)

    print("\n1. Open Naukri for manual inspection")
    print("2. Run Playwright collector demonstration")

    choice = input("\nEnter your choice: ").strip()

    if choice == "1":

        await open_naukri()
        return

    if choice != "2":

        print("Invalid choice.")
        return

    # Generate local sample pages.
    create_sample_pages()

    print("\nSample job pages created.")

    # Get search filters.
    title_filter, location_filter, max_pages = (
        get_user_input()
    )

    logging.info("Job collection started")

    async with async_playwright() as playwright:

        browser = await playwright.chromium.launch(
            headless=True
        )

        page = await browser.new_page()

        try:

            first_page = SAMPLE_DIR / "page-1.html"

            await page.goto(
                first_page.resolve().as_uri(),
                wait_until="domcontentloaded"
            )

            # Collect all available pages.
            all_jobs = await collect_all_pages(
                page,
                max_pages
            )

        except Exception as error:

            logging.exception("Collection failed")

            print(f"\nError: {error}")

            all_jobs = []

        finally:

            await browser.close()

    total_collected = len(all_jobs)

    # Apply title and location filters.
    filtered_jobs = filter_jobs(
        all_jobs,
        title_filter,
        location_filter
    )

    total_filtered = len(filtered_jobs)

    # Remove duplicate listings.
    unique_jobs = remove_duplicates(filtered_jobs)

    total_saved = len(unique_jobs)

    total_duplicates = (
        total_filtered - total_saved
    )

    # Save the final results.
    save_jobs(unique_jobs)

    # Display summary.
    display_summary(
        total_collected,
        total_filtered,
        total_duplicates,
        total_saved
    )

    logging.info(
        "Collection completed. Collected=%s, Saved=%s",
        total_collected,
        total_saved
    )


# ==========================================
# PROGRAM EXECUTION
# ==========================================

if __name__ == "__main__":

    asyncio.run(main())
