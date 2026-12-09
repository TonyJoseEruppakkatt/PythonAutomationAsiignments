
import pandas as pd
import os


def extract_reports(page):

    print("Navigating to products dashboard...")

    # Check whether session is still active
    if "/inventory.html" not in page.url:
        raise Exception("Session expired. Please login again.")

    # Wait for products to load
    page.locator(".inventory_list").wait_for(
        state="visible",
        timeout=10000
    )

    print("Extracting product information...")

    products = page.locator(".inventory_item").all()

    data = []

    for product in products:

        name = product.locator(
            ".inventory_item_name"
        ).inner_text()

        description = product.locator(
            ".inventory_item_desc"
        ).inner_text()

        price = product.locator(
            ".inventory_item_price"
        ).inner_text()

        data.append({
            "Product Name": name,
            "Description": description,
            "Price": price
        })

    print("Products extracted:", len(data))

    return data


def save_reports(data):

    os.makedirs("output", exist_ok=True)

    if not data:
        print("No product information found.")
        return

    df = pd.DataFrame(data)

    df.to_csv(
        "output/reports.csv",
        index=False
    )

    df.to_excel(
        "output/reports.xlsx",
        index=False
    )

    print("CSV report saved successfully!")
    print("Excel report saved successfully!")
