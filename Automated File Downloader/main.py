
import os
import csv
import json
import requests
import mimetypes

from datetime import datetime
from urllib.parse import urlparse, unquote


# ==========================================
# LOAD CONFIGURATION
# ==========================================

def load_config():

    try:

        with open("config.json", "r") as file:
            config = json.load(file)

        return config

    except FileNotFoundError:

        print("Configuration file not found.")
        return None

    except json.JSONDecodeError:

        print("Invalid JSON configuration.")
        return None


# ==========================================
# CREATE REQUIRED FOLDERS
# ==========================================

def create_folders(config):

    os.makedirs(
        config["destination_folder"],
        exist_ok=True
    )

    os.makedirs(
        config["report_folder"],
        exist_ok=True
    )


# ==========================================
# READ URLS FROM CSV OR TXT
# ==========================================

def read_urls(file_path):

    urls = []

    if not os.path.exists(file_path):

        print("Input file does not exist.")
        return urls

    extension = os.path.splitext(file_path)[1].lower()

    try:

        if extension == ".csv":

            with open(file_path, "r", newline="") as file:

                reader = csv.DictReader(file)

                if not reader.fieldnames or "url" not in reader.fieldnames:
                    print("CSV must contain a 'url' column.")
                    return urls

                for row in reader:

                    url = row.get("url", "").strip()

                    if url:
                        urls.append(url)

        elif extension == ".txt":

            with open(file_path, "r") as file:

                for line in file:

                    url = line.strip()

                    if url:
                        urls.append(url)

        else:

            print("Only CSV and TXT files are supported.")

    except OSError as error:

        print("Error reading input file:", error)

    return urls


# ==========================================
# VALIDATE URL
# ==========================================

def validate_url(url):

    try:

        parsed_url = urlparse(url)

        return (
            parsed_url.scheme in ["http", "https"]
            and bool(parsed_url.netloc)
        )

    except ValueError:

        return False


# ==========================================
# GENERATE FILENAME
# ==========================================

def generate_filename(url, response):

    parsed_url = urlparse(url)

    # Extract filename from URL

    filename = unquote(
        os.path.basename(parsed_url.path)
    )

    # Read content type from response headers

    content_type = response.headers.get(
        "Content-Type", ""
    ).split(";")[0].strip().lower()

    # Determine extension

    extension = os.path.splitext(filename)[1]

    if not extension:

        extension = mimetypes.guess_extension(
            content_type
        ) or ""

    # Generate meaningful filename

    if not filename or filename in [".", ".."]:

        filename = "downloaded_file" + extension

    elif not os.path.splitext(filename)[1]:

        filename = filename + extension

    # Clean filename

    filename = os.path.basename(filename)

    return filename


# ==========================================
# GENERATE UNIQUE FILENAME
# ==========================================

def get_unique_filename(folder, filename):

    name, extension = os.path.splitext(filename)

    counter = 1

    new_filename = filename

    while os.path.exists(
        os.path.join(folder, new_filename)
    ):

        new_filename = f"{name}_{counter}{extension}"

        counter += 1

    return new_filename


# ==========================================
# DOWNLOAD FILE
# ==========================================


def download_file(url, config):

    folder = config["destination_folder"]

    max_retries = config["retry_attempts"]

    for attempt in range(1, max_retries + 1):

        try:

            if not validate_url(url):

                print("Invalid URL:", url)

                return {
                    "filename": "",
                    "status": "Failed",
                    "size": 0
                }

            print(
                f"\nDownloading: {url}"
            )

            print(
                f"Attempt {attempt} of {max_retries}"
            )

            with requests.get(
                url,
                stream=True,
                timeout=config["timeout"]
            ) as response:

                response.raise_for_status()

                filename = generate_filename(
                    url,
                    response
                )

                file_path = os.path.join(
                    folder,
                    filename
                )

                # Check whether file already exists

                if os.path.exists(file_path):

                    print("File already exists:", filename)

                    return {
                        "filename": filename,
                        "status": "Already Exists",
                        "size": os.path.getsize(file_path)
                    }

                total_size = 0

                # Download file

                with open(file_path, "wb") as file:

                    for chunk in response.iter_content(
                        chunk_size=config["chunk_size"]
                    ):

                        if chunk:

                            file.write(chunk)

                            total_size += len(chunk)

                # Validate downloaded file

                content_length = response.headers.get(
                    "Content-Length"
                )

                if content_length is not None:

                    if total_size != int(content_length):

                        os.remove(file_path)

                        raise ValueError(
                            "Downloaded file size mismatch."
                        )

                if total_size == 0:

                    os.remove(file_path)

                    raise ValueError(
                        "Downloaded file is empty."
                    )

                print(
                    "Download successful:",
                    filename
                )

                return {
                    "filename": filename,
                    "status": "Success",
                    "size": total_size
                }

        except (
            requests.exceptions.RequestException,
            OSError,
            ValueError
        ) as error:

            print(
                f"Download attempt {attempt} failed."
            )

            print("Reason:", error)

            if attempt < max_retries:

                print("Retrying download...")

            else:

                print("Maximum retry attempts reached.")

                return {
                    "filename": "",
                    "status": "Failed",
                    "size": 0
                }

    return {
        "filename": "",
        "status": "Failed",
        "size": 0
    }



# ==========================================
# GENERATE DOWNLOAD REPORT
# ==========================================

def generate_report(report_data, config):

    report_path = os.path.join(
        config["report_folder"],
        config["report_file"]
    )

    fieldnames = [
        "URL",
        "Filename",
        "Download Status",
        "File Size (Bytes)",
        "Download Timestamp"
    ]

    try:

        with open(
            report_path,
            "w",
            newline=""
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            writer.writerows(report_data)

        print("\nDownload report generated successfully.")

    except OSError as error:

        print("Report generation failed:", error)


# ==========================================
# MAIN FUNCTION
# ==========================================

def main():

    print("=" * 50)
    print("       AUTOMATED FILE DOWNLOADER")
    print("=" * 50)

    config = load_config()

    if config is None:
        return

    create_folders(config)

    urls = read_urls(config["input_file"])

    if not urls:

        print("No URLs found.")

        return

    print("\nTotal URLs found:", len(urls))

    report_data = []

    for url in urls:

        result = download_file(url, config)

        if result is None:
            continue

        report_data.append({

            "URL": url,

            "Filename": result["filename"],

            "Download Status": result["status"],

            "File Size (Bytes)": result["size"],

            "Download Timestamp": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

        })

    generate_report(report_data, config)

    # Display summary

    successful = sum(
        1 for item in report_data
        if item["Download Status"] == "Success"
    )

    failed = sum(
        1 for item in report_data
        if item["Download Status"] == "Failed"
    )

    existing = sum(
        1 for item in report_data
        if item["Download Status"] == "Already Exists"
    )

    print("\n" + "=" * 50)
    print("             DOWNLOAD SUMMARY")
    print("=" * 50)

    print("Total URLs       :", len(urls))
    print("Successful       :", successful)
    print("Already Exists   :", existing)
    print("Failed           :", failed)

    print("=" * 50)


# ==========================================
# PROGRAM START
# ==========================================

if __name__ == "__main__":

    main()
