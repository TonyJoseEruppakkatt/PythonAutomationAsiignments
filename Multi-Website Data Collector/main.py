
import requests
import pandas as pd
import json
import re
import logging

from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


# ==========================================
# 1. LOAD CONFIGURATION
# ==========================================

def load_config():

    with open("config.json", "r") as file:
        config = json.load(file)

    return config


# ==========================================
# 2. SETUP LOGGING
# ==========================================

def setup_logging(config):

    log_folder = Path(config["settings"]["log_folder"])

    log_folder.mkdir(parents=True, exist_ok=True)

    logging.basicConfig(
        filename=log_folder / "collector.log",
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        encoding="utf-8",
        force=True
    )


# ==========================================
# 3. COMMON DATA NORMALISATION
# ==========================================

def clean_product_name(name):

    if not name:
        return "Unknown Product"

    name = re.sub(r"\s+", " ", str(name))

    return name.strip()


def clean_brand(name):

    if not name:
        return "Unknown"

    return str(name).strip().title()


def convert_price(price):

    if price is None:
        return None

    try:

        if isinstance(price, str):

            price = price.replace(",", "")
            price = re.sub(r"[^0-9.]", "", price)

        return round(float(price), 2)

    except (ValueError, TypeError):

        return None


def identify_brand(product_name):

    known_brands = [
        "Apple",
        "Samsung",
        "Dell",
        "HP",
        "Lenovo",
        "Acer",
        "Asus",
        "Microsoft",
        "Sony",
        "Logitech",
        "Xiaomi",
        "Google",
        "OnePlus",
        "Huawei",
        "Amazon",
        "JBL",
        "Canon",
        "Nikon",
        "MSI",
        "Razer",
        "Intel",
        "AMD",
        "TP-Link"
    ]

    for brand in known_brands:

        if product_name.lower().startswith(brand.lower()):

            return brand

    return "Unknown"


# ==========================================
# 4. COMMON PRODUCT STRUCTURE
# ==========================================

def create_product(
    name,
    brand,
    price,
    url,
    source,
    currency
):

    return {
        "Product Name": clean_product_name(name),
        "Brand": clean_brand(brand),
        "Price": convert_price(price),
        "Currency": currency,
        "Product URL": url,
        "Source Website": source
    }


# ==========================================
# 5. API REQUEST FUNCTION
# ==========================================

def fetch_api_data(url):

    response = requests.get(
        url,
        timeout=20,
        headers={
            "User-Agent": "Mozilla/5.0 ProductCollector/1.0"
        }
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# 6. COLLECT FROM DUMMYJSON API
# ==========================================

def collect_dummyjson(config):

    print("\nCollecting from DummyJSON API...")

    products = []

    source_config = config["sources"]["dummyjson"]

    try:

        for category in source_config["categories"]:

            url = (
                source_config["url"]
                + "/"
                + category
            )

            data = fetch_api_data(url)

            for item in data.get("products", []):

                name = item.get("title", "")

                brand = item.get("brand")

                if not brand:
                    brand = identify_brand(name)

                product_url = (
                    "https://dummyjson.com/products/"
                    + str(item.get("id"))
                )

                product = create_product(

                    name=name,

                    brand=brand,

                    price=item.get("price"),

                    url=product_url,

                    source="DummyJSON",

                    currency=config["settings"]["currency"]
                )

                products.append(product)

        print("DummyJSON records:", len(products))

        logging.info(
            "DummyJSON collected %s products",
            len(products)
        )

    except Exception as error:

        print("DummyJSON collection failed:", error)

        logging.exception("DummyJSON collection failed")

    return products


# ==========================================
# 7. COLLECT FROM FAKESTORE API
# ==========================================

def collect_fakestore(config):

    print("\nCollecting from FakeStore API...")

    products = []

    source_config = config["sources"]["fakestore"]

    try:

        data = fetch_api_data(source_config["url"])

        for item in data:

            name = item.get("title", "")

            brand = identify_brand(name)

            product_url = (
                "https://fakestoreapi.com/products/"
                + str(item.get("id"))
            )

            product = create_product(

                name=name,

                brand=brand,

                price=item.get("price"),

                url=product_url,

                source="FakeStore API",

                currency=config["settings"]["currency"]
            )

            products.append(product)

        print("FakeStore records:", len(products))

        logging.info(
            "FakeStore collected %s products",
            len(products)
        )

    except Exception as error:

        print("FakeStore collection failed:", error)

        logging.exception("FakeStore collection failed")

    return products


# ==========================================
# 8. SCRAPE WITH PLAYWRIGHT AND BEAUTIFULSOUP
# ==========================================

def collect_webscraper(config):

    print("\nCollecting from WebScraper website...")

    products = []

    source_config = config["sources"]["webscraper"]

    max_pages = source_config["max_pages"]

    try:

        with sync_playwright() as playwright:

            browser = playwright.chromium.launch(
                headless=True
            )

            page = browser.new_page()

            current_url = source_config["url"]

            for page_number in range(max_pages):

                print(
                    "Scraping page:",
                    page_number + 1
                )

                page.goto(
                    current_url,
                    wait_until="domcontentloaded",
                    timeout=30000
                )

                page.locator(".thumbnail").first.wait_for(
                    state="visible",
                    timeout=15000
                )

                # Get the rendered HTML
                html = page.content()

                # Parse HTML using BeautifulSoup
                soup = BeautifulSoup(
                    html,
                    "html.parser"
                )

                product_cards = soup.select(".thumbnail")

                if not product_cards:

                    print("No products found on this page.")

                    break

                for card in product_cards:

                    name_tag = card.select_one("a.title")

                    price_tag = card.select_one(".price")

                    if not name_tag or not price_tag:
                        continue

                    name = name_tag.get("title") or name_tag.get_text(
                        strip=True
                    )

                    price = price_tag.get_text(
                        strip=True
                    )

                    product_link = name_tag.get("href")

                    if product_link:

                        if product_link.startswith("/"):
                            product_link = (
                                "https://webscraper.io"
                                + product_link
                            )

                        elif not product_link.startswith("http"):
                            product_link = (
                                "https://webscraper.io/"
                                + product_link
                            )

                    brand = identify_brand(name)

                    product = create_product(

                        name=name,

                        brand=brand,

                        price=price,

                        url=product_link or current_url,

                        source="WebScraper",

                        currency=config["settings"]["currency"]
                    )

                    products.append(product)

                # Find the next page
                next_button = page.locator(
                    'a[rel="next"]'
                )

                if next_button.count() == 0:
                    break

                if not next_button.is_visible():
                    break

                next_url = next_button.get_attribute("href")

                if not next_url:
                    break

                if next_url.startswith("/"):
                    current_url = (
                        "https://webscraper.io"
                        + next_url
                    )

                else:
                    current_url = next_url

            browser.close()

        print("WebScraper records:", len(products))

        logging.info(
            "WebScraper collected %s products",
            len(products)
        )

    except Exception as error:

        print("WebScraper collection failed:", error)

        logging.exception("WebScraper collection failed")

    return products


# ==========================================
# 9. COMBINE ALL PRODUCTS
# ==========================================

def combine_products(all_products):

    print("\nCombining product records...")

    if not all_products:

        print("No products were collected.")

        return pd.DataFrame()

    df = pd.DataFrame(all_products)

    return df


# ==========================================
# 10. REMOVE DUPLICATES
# ==========================================

def remove_duplicates(df):

    if df.empty:
        return df

    before_count = len(df)

    df = df.drop_duplicates(
        subset=[
            "Product Name",
            "Brand",
            "Price"
        ]
    )

    after_count = len(df)

    print(
        "Duplicates removed:",
        before_count - after_count
    )

    return df.reset_index(drop=True)


# ==========================================
# 11. FILTER PRODUCTS BY PRICE
# ==========================================

def filter_products(df, config):

    if df.empty:
        return df

    settings = config["settings"]

    minimum = settings["minimum_price"]

    maximum = settings["maximum_price"]

    df = df[
        (df["Price"].notna())
        & (df["Price"] >= minimum)
        & (df["Price"] <= maximum)
    ]

    return df.reset_index(drop=True)


# ==========================================
# 12. GENERATE SUMMARY
# ==========================================

def generate_summary(df):

    print("\n========== COLLECTION SUMMARY ==========")

    print("Total products:", len(df))

    if df.empty:
        return

    print("\nProducts collected from each source:")

    print(
        df["Source Website"].value_counts()
    )

    print("\nBrand-wise product count:")

    print(
        df["Brand"].value_counts()
    )

    print("\nAverage product price:")

    print(
        round(df["Price"].mean(), 2)
    )

    print("\nLowest product price:")

    print(
        round(df["Price"].min(), 2)
    )

    print("\nHighest product price:")

    print(
        round(df["Price"].max(), 2)
    )


# ==========================================
# 13. SAVE CSV AND EXCEL REPORTS
# ==========================================

def save_reports(df, config):

    if df.empty:

        print("No data available to save.")

        return

    output_folder = Path(
        config["settings"]["output_folder"]
    )

    output_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    csv_path = (
        output_folder / "consolidated_products.csv"
    )

    excel_path = (
        output_folder / "consolidated_products.xlsx"
    )

    df.to_csv(
        csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    df.to_excel(
        excel_path,
        index=False
    )

    print("\nReports generated successfully!")

    print("CSV:", csv_path)

    print("Excel:", excel_path)

    logging.info("Reports saved successfully")


# ==========================================
# 14. MAIN FUNCTION
# ==========================================

def main():

    print("=" * 55)

    print("       MULTI-WEBSITE DATA COLLECTOR")

    print("=" * 55)

    config = load_config()

    setup_logging(config)

    all_products = []

    sources = config["sources"]

    # Collect from source 1
    if sources["dummyjson"]["enabled"]:

        all_products.extend(
            collect_dummyjson(config)
        )

    # Collect from source 2
    if sources["fakestore"]["enabled"]:

        all_products.extend(
            collect_fakestore(config)
        )

    # Collect from source 3
    if sources["webscraper"]["enabled"]:

        all_products.extend(
            collect_webscraper(config)
        )

    print("\nTotal collected records:", len(all_products))

    # Combine all records
    df = combine_products(all_products)

    if df.empty:
        print("\nCollection finished without usable data.")
        return

    # Remove duplicates if enabled
    if config["settings"]["remove_duplicates"]:

        df = remove_duplicates(df)

    # Apply price filtering
    df = filter_products(df, config)

    # Generate summary
    generate_summary(df)

    # Save reports
    save_reports(df, config)

    print("\nCollection process completed!")


# ==========================================
# PROGRAM START
# ==========================================

if __name__ == "__main__":

    main()
