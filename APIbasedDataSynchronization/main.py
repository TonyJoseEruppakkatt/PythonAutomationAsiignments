
from api_client import fetch_customers

from database import create_table

from sync import synchronise_customers


def main():

    print("=" * 55)
    print("       API DATA SYNCHRONISATION SYSTEM")
    print("=" * 55)

    try:

        # Step 1: Create database table

        create_table()

        # Step 2: Fetch API records

        print("\nConnecting to external API...")

        customers = fetch_customers()

        if customers is None:

            print("Synchronisation stopped due to API failure.")

            return

        # Step 3: Synchronise database

        print("\nStarting synchronisation...\n")

        result = synchronise_customers(customers)

        # Step 4: Display summary

        print("\n" + "=" * 55)
        print("SYNCHRONISATION SUMMARY")
        print("=" * 55)

        print("Total Retrieved:", len(customers))

        print("Inserted:", result["inserted"])

        print("Updated:", result["updated"])

        print("Unchanged:", result["unchanged"])

        print("Failed:", result["failed"])

        print("=" * 55)

        print("\nSynchronisation completed.")

    except Exception as error:

        print("Application Error:", error)


if __name__ == "__main__":

    main()
