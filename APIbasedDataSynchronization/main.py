
from datetime import datetime, timezone

from api_client import fetch_customers

from database import (
    create_table,
    create_sync_table,
    get_last_sync_time,
    update_last_sync_time
)

from sync import synchronise_customers


def main():

    print("=" * 55)
    print("INCREMENTAL DATA SYNCHRONISATION")
    print("=" * 55)

    try:

        # Step 1: Create database tables

        create_table()
        create_sync_table()

        # Step 2: Get previous sync timestamp

        last_sync_time = get_last_sync_time()

        print("\nPrevious sync time:", last_sync_time)

        # Step 3: Retrieve modified customers

        print("\nFetching modified customer records...")

        customers = fetch_customers(last_sync_time)

        if customers is None:

            print("API retrieval failed.")
            return

        # Step 4: Synchronise records

        print("\nSynchronising customers...")

        result = synchronise_customers(customers)

        # Step 5: Check for processing failures

        if result["failed"] > 0:

            print("Some records failed.")
            print("Previous sync timestamp retained.")
            return

        # Step 6: Save successful sync timestamp

        new_sync_time = datetime.now(
            timezone.utc
        ).isoformat()

        update_last_sync_time(new_sync_time)

        # Step 7: Display summary

        print("\n" + "=" * 55)
        print("INCREMENTAL SYNC SUMMARY")
        print("=" * 55)

        print("Retrieved:", len(customers))
        print("Inserted:", result["inserted"])
        print("Updated:", result["updated"])
        print("Unchanged:", result["unchanged"])
        print("Failed:", result["failed"])

        print("\nLast successful sync:", new_sync_time)

        print("=" * 55)

    except Exception as error:

        print("Application Error:", error)


if __name__ == "__main__":

    main()
