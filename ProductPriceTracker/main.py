
import requests
from bs4 import BeautifulSoup
import csv
import os
from datetime import datetime
from urllib.parse import urlparse


# CSV file location
OUTPUT_FOLDER = "output"
HISTORY_FILE = os.path.join(OUTPUT_FOLDER, "price_history.csv")


# Create output folder
def create_output_folder():

    os.makedirs(OUTPUT_FOLDER, exist_ok=True)


# Fetch webpage
def fetch_webpage(url):

    headers = {
        "User-Agent": "Mozilla/5.0"
    }

    try:

        response = requests.get(
            url,
            headers=headers,
            timeout=15
        )

        response.raise_for_status()

        return response.text

    except requests.exceptions.RequestException as e:

        print("Error fetching webpage:", e)

        return None


# Extract product information

def extract_product_details(html, url):

    from urllib.parse import urlsplit, urlunsplit

    # Convert Shopify product URL into JSON URL
    parts = urlsplit(url)

    json_url = urlunsplit((
        parts.scheme,
        parts.netloc,
        parts.path.rstrip("/") + ".js",
        "",
        ""
    ))

    try:

        response = requests.get(
            json_url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15
        )

        response.raise_for_status()

        product_data = response.json()

        product_name = product_data["title"]

        # Shopify stores price in paise
        current_price = product_data["price"] / 100

        availability = (
            "In Stock"
            if product_data["available"]
            else "Out of Stock"
        )

        return {
            "product_name": product_name,
            "price": current_price,
            "availability": availability,
            "url": url
        }

    except (requests.exceptions.RequestException,
            ValueError,
            KeyError,
            TypeError):

        print("Shopify product data unavailable.")

        return None

# Save price history
def save_price_history(product):

    file_exists = os.path.isfile(HISTORY_FILE)

    collection_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(
        HISTORY_FILE,
        "a",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.writer(file)

        if not file_exists:

            writer.writerow([
                "Product Name",
                "Price",
                "Availability",
                "URL",
                "Collection Time"
            ])

        writer.writerow([
            product["product_name"],
            product["price"],
            product["availability"],
            product["url"],
            collection_time
        ])

    print("Price history saved successfully!")


# Get previous product price
def get_previous_price(product_url):

    if not os.path.exists(HISTORY_FILE):
        return None

    previous_price = None

    with open(
        HISTORY_FILE,
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            if row["URL"] == product_url:
                previous_price = float(row["Price"])

    return previous_price

def read_product_urls():

    product_urls = []

    with open(
        "products.csv",
        "r",
        newline="",
        encoding="utf-8"
    ) as file:

        reader = csv.DictReader(file)

        for row in reader:

            url = row["Product URL"].strip()

            if url:
                product_urls.append(url)

    return product_urls

def generate_price_reduction_report(reductions):

    report_file = os.path.join(
        OUTPUT_FOLDER,
        "price_reduction_report.csv"
    )

    # Sort by largest price reduction
    reductions.sort(
        key=lambda item: item["reduction"],
        reverse=True
    )

    fieldnames = [
        "Product Name",
        "Previous Price",
        "Current Price",
        "Price Reduction",
        "Reduction Percentage",
        "URL"
    ]

    with open(
        report_file,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(reductions)

    print("\nPrice reduction report generated!")
    print("Location:", report_file)


# Compare prices
def compare_prices(previous_price, current_price):

    if previous_price is None:

        print("No previous price available.")
        print("This is the first price record.")

        return

    difference = current_price - previous_price

    print("\n========== PRICE COMPARISON ==========")

    print(f"Previous Price: ₹{previous_price:,.2f}")

    print(f"Current Price: ₹{current_price:,.2f}")

    print(f"Price Change: ₹{difference:,.2f}")

    if difference < 0:

        print("Status: Price Decreased")

    elif difference > 0:

        print("Status: Price Increased")

    else:

        print("Status: Price Unchanged")


def identify_website(url):

    domain = urlparse(url).netloc.lower()

    if "headphonezone.in" in domain:
        return "shopify"

    elif "amazon.in" in domain:
        return "amazon"

    else:
        return "html"

# Main program
def main():

    print("===================================")
    print("    MULTI-PRODUCT PRICE TRACKER")
    print("===================================")

    create_output_folder()

    product_urls = read_product_urls()

    if not product_urls:

        print("No product URLs found!")
        return

    reductions = []

    for product_url in product_urls:

        print("\nChecking product:", product_url)

        html = fetch_webpage(product_url)

        if html is None:
            continue

        product = extract_product_details(
            html,
            product_url
        )

        if product is None:
            continue

        # Get previous price before saving current price
        previous_price = get_previous_price(product_url)

        current_price = float(product["price"])

        print("\nProduct:", product["product_name"])
        print(f"Current Price: ₹{current_price:,.2f}")

        compare_prices(
            previous_price,
            current_price
        )

        # Check whether price decreased
        if previous_price is not None:

            if current_price < previous_price:

                reduction = previous_price - current_price

                percentage = (
                    reduction / previous_price
                ) * 100

                reductions.append({

                    "Product Name": product["product_name"],

                    "Previous Price": previous_price,

                    "Current Price": current_price,

                    "Price Reduction": round(reduction, 2),

                    "Reduction Percentage": round(percentage, 2),

                    "URL": product_url

                })

        # Save current price
        save_price_history(product)

    # Generate final report
    generate_price_reduction_report(reductions)

    print("\n========== FINAL SUMMARY ==========")

    print("Products monitored:", len(product_urls))

    print("Products with price reductions:", len(reductions))

    if reductions:

        print("\nLargest price reductions:")

        for item in reductions:

            print(
                item["Product Name"],
                "| Reduction: ₹",
                item["Price Reduction"]
            )

    else:

        print("No price reductions found.")


if __name__ == "__main__":

    main()