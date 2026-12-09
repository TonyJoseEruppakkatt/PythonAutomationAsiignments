
import requests

API_URL = "https://jsonplaceholder.typicode.com/users"


def fetch_customers(last_sync_time=None):

    customers = []

    page = 1
    limit = 3

    try:

        while True:

            print(f"Fetching API page {page}...")

            params = {
                "_page": page,
                "_limit": limit
            }

            response = requests.get(
                API_URL,
                params=params,
                timeout=15
            )

            response.raise_for_status()

            data = response.json()

            if not data:
                break

            customers.extend(data)

            page += 1

        print(
            f"Total customers retrieved: {len(customers)}"
        )

        # JSONPlaceholder does not support updated_since.
        # Return all records for local comparison.

        return customers

    except requests.exceptions.RequestException as error:

        print("API Error:", error)

        return None
