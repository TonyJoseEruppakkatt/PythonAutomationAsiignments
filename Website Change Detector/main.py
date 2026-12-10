
import json
import schedule
import time
import logging

from pathlib import Path
from datetime import datetime

from modules.content_extractor import fetch_and_extract
from modules.change_detector import generate_hash
from modules.storage import (
    load_previous_data,
    save_previous_data,
    append_history
)
from modules.notifier import send_change_email
from modules.report_generator import generate_reports


BASE_DIR = Path(__file__).resolve().parent

CONFIG_FILE = BASE_DIR / "config.json"
DATA_DIR = BASE_DIR / "data"
REPORT_DIR = BASE_DIR / "reports"
LOG_DIR = BASE_DIR / "logs"

PREVIOUS_FILE = DATA_DIR / "previous_data.json"
HISTORY_FILE = DATA_DIR / "change_history.json"


def setup_folders():
    DATA_DIR.mkdir(exist_ok=True)
    REPORT_DIR.mkdir(exist_ok=True)
    LOG_DIR.mkdir(exist_ok=True)


def load_config():
    with open(CONFIG_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def check_all_websites(config):
    print("\n=======================================================")
    print("          WEBSITE CHANGE DETECTOR")
    print("=======================================================")

    previous_data = load_previous_data(str(PREVIOUS_FILE))
    all_changes = []

    timeout = config.get("timeout", 20)
    retries = config.get("retry_attempts", 3)

    for website in config.get("websites", []):

        website_name = website["name"]
        url = website["url"]
        method = website.get("method", "requests")

        print(f"\nChecking website: {website_name}")

        sections = website.get("sections", [])

        if not sections:
            print("No monitoring sections configured.")
            continue

        for section in sections:

            section_name = section["name"]
            selector = section["selector"]

            important = section.get(
                "important",
                website.get("important", False)
            )

            # Create a separate storage key for each section.
            record_key = f"{website_name}::{section_name}"

            print(f"\nMonitoring section: {section_name}")
            print(f"CSS Selector: {selector}")

            try:
                new_content = fetch_and_extract(
                    url=url,
                    selector=selector,
                    method=method,
                    timeout=timeout,
                    retries=retries
                )

                if not new_content:
                    print("No content extracted. Previous data retained.")
                    continue

                new_hash = generate_hash(new_content)
                detected_at = datetime.now().isoformat()

                # First successful check: save baseline.
                if record_key not in previous_data:

                    previous_data[record_key] = {
                        "website": website_name,
                        "section": section_name,
                        "url": url,
                        "selector": selector,
                        "content": new_content,
                        "hash": new_hash,
                        "last_checked": detected_at
                    }

                    print("Initial section content saved successfully.")
                    continue

                old_record = previous_data[record_key]
                old_content = old_record.get("content", "")
                old_hash = old_record.get("hash", "")

                if new_hash != old_hash:

                    print("CHANGE DETECTED!")

                    change = {
                        "website": website_name,
                        "section": section_name,
                        "url": url,
                        "old_content": old_content,
                        "new_content": new_content,
                        "detected_at": detected_at,
                        "important": important
                    }

                    all_changes.append(change)

                    append_history(
                        str(HISTORY_FILE),
                        change
                    )

                    if important:
                        send_change_email(
                            config.get("email", {}),
                            change
                        )

                    print("Previous content:")
                    print(old_content)

                    print("New content:")
                    print(new_content)

                else:
                    print("No changes detected in this section.")

                # Update only after successful extraction.
                previous_data[record_key] = {
                    "website": website_name,
                    "section": section_name,
                    "url": url,
                    "selector": selector,
                    "content": new_content,
                    "hash": new_hash,
                    "last_checked": detected_at
                }

            except Exception as error:
                print(
                    f"Section monitoring failed "
                    f"({section_name}): {error}"
                )

    save_previous_data(
        str(PREVIOUS_FILE),
        previous_data
    )

    if all_changes:
        generate_reports(
            all_changes,
            str(REPORT_DIR)
        )
        print("\nChange reports generated successfully.")
    else:
        print("\nNo changes detected in this monitoring cycle.")

    print("\nWebsite checking completed.")
    print("=======================================================")


def main():
    setup_folders()

    logging.basicConfig(
        filename=str(LOG_DIR / "monitor.log"),
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

    print("Loading configuration...")

    config = load_config()

    print(
        "Total websites configured:",
        len(config.get("websites", []))
    )

    # Perform the first check immediately.
    check_all_websites(config)

    interval = config.get("check_interval_minutes", 5)

    schedule.every(interval).minutes.do(
        check_all_websites,
        config
    )

    print(f"\nNext check scheduled every {interval} minutes.")
    print("Website monitoring is running.")
    print("Press CTRL+C to stop.")

    try:
        while True:
            schedule.run_pending()
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nWebsite monitoring stopped.")


if __name__ == "__main__":
    main()
