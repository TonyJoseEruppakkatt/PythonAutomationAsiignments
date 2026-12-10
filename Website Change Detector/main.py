import json
import logging
import time
import schedule

from pathlib import Path
from datetime import datetime

from modules.content_extractor import fetch_and_extract

from modules.change_detector import (
    generate_hash,
    has_changed
)

from modules.storage import (
    load_previous_data,
    save_previous_data,
    append_history
)

from modules.report_generator import generate_reports

from modules.notifier import send_change_email


# Project directory

BASE_DIR = Path(__file__).resolve().parent

CONFIG_PATH = BASE_DIR / "config.json"

DATA_DIR = BASE_DIR / "data"

REPORT_DIR = BASE_DIR / "reports"

LOG_DIR = BASE_DIR / "logs"


# Create required folders

def setup_folders():

    DATA_DIR.mkdir(exist_ok=True)

    REPORT_DIR.mkdir(exist_ok=True)

    LOG_DIR.mkdir(exist_ok=True)

    logging.basicConfig(
        filename=LOG_DIR / "monitor.log",
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8"
    )


# Load configuration

def load_config():

    with open(
        CONFIG_PATH,
        "r",
        encoding="utf-8"
    ) as file:

        config = json.load(file)

    return config


# Monitor all configured websites

def check_all_websites(config):

    print("\n" + "=" * 55)

    print("          WEBSITE CHANGE DETECTOR")

    print("=" * 55)

    previous_file = DATA_DIR / "previous_data.json"

    history_file = DATA_DIR / "change_history.json"

    previous_data = load_previous_data(
        previous_file
    )

    changes = []

    checked_at = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    websites = config.get("websites", [])

    for website in websites:

        name = website["name"]

        url = website["url"]

        selector = website["selector"]

        method = website.get(
            "method",
            "requests"
        )

        print(f"\nChecking website: {name}")

        try:

            # Extract website content

            new_content = fetch_and_extract(
                url=url,
                selector=selector,
                method=method,
                timeout=config.get(
                    "request_timeout_seconds",
                    20
                ),
                retries=config.get(
                    "retry_attempts",
                    3
                )
            )

            # Do not replace old data with empty content

            if not new_content:

                print("No content extracted. Previous data retained.")

                logging.warning(
                    "Empty content extracted from %s",
                    name
                )

                continue

            # Generate new hash

            new_hash = generate_hash(
                new_content
            )

            # First-time website monitoring

            if name not in previous_data:

                previous_data[name] = {
                    "url": url,
                    "selector": selector,
                    "content": new_content,
                    "hash": new_hash,
                    "last_checked": checked_at
                }

                print("Initial content saved successfully.")

                logging.info(
                    "Initial content saved for %s",
                    name
                )

                continue

            # Retrieve old content

            old_record = previous_data[name]

            old_content = old_record.get(
                "content",
                []
            )

            old_hash = old_record.get(
                "hash",
                generate_hash(old_content)
            )

            # Compare hashes

            if has_changed(old_hash, new_hash):

                print("\nCHANGE DETECTED!")

                print(
                    "Old Content:",
                    " | ".join(old_content)
                )

                print(
                    "New Content:",
                    " | ".join(new_content)
                )

                change = {

                    "website": name,

                    "url": url,

                    "old_content": old_content,

                    "new_content": new_content,

                    "detected_at": checked_at,

                    "important": bool(
                        website.get("important", False)
                    )
                }

                changes.append(change)

                # Save change history

                append_history(
                    history_file,
                    change
                )

                logging.info(
                    "Change detected for %s",
                    name
                )

                # Send email for important changes

                if change["important"]:

                    send_change_email(
                        config.get("email", {}),
                        change
                    )

            else:

                print("No changes detected.")

                logging.info(
                    "No changes detected for %s",
                    name
                )

            # Update previous content after successful extraction

            previous_data[name] = {

                "url": url,

                "selector": selector,

                "content": new_content,

                "hash": new_hash,

                "last_checked": checked_at
            }

        except Exception as error:

            print(
                f"Website monitoring failed: {error}"
            )

            logging.exception(
                "Error monitoring website %s",
                name
            )

    # Save latest website information

    save_previous_data(
        previous_file,
        previous_data
    )

    # Generate reports if changes exist

    if changes:

        generate_reports(
            changes,
            REPORT_DIR
        )

        print("\nReports generated successfully.")

    else:

        print("\nNo changes detected in this monitoring cycle.")

    print("\nWebsite checking completed.")

    print("=" * 55)


# Main function

def main():

    setup_folders()

    config = load_config()

    websites = config.get(
        "websites",
        []
    )

    if not websites:

        print("No websites configured.")

        return

    print("Loading configuration...")

    print(
        f"Total websites configured: {len(websites)}"
    )

    # Perform initial check immediately

    check_all_websites(config)

    # Schedule future checks

    interval = max(
        1,
        int(config.get("check_interval_minutes", 5))
    )

    schedule.every(interval).minutes.do(
        check_all_websites,
        config
    )

    print(
        f"\nNext check scheduled every {interval} minutes."
    )

    print("Website monitoring is running.")

    print("Press CTRL+C to stop.")

    try:

        while True:

            schedule.run_pending()

            time.sleep(1)

    except KeyboardInterrupt:

        print("\nWebsite monitoring stopped.")


# Program execution

if __name__ == "__main__":

    main()