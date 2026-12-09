
from database import (
    get_customer,
    insert_customer,
    update_customer
)

from logger_config import (
    log_inserted,
    log_updated,
    log_unchanged,
    log_error
)


def synchronise_customers(customers):

    inserted = 0
    updated = 0
    unchanged = 0
    failed = 0

    for customer in customers:

        try:

            customer_id = customer["id"]

            address = customer.get("address", {})
            company = customer.get("company", {})

            new_data = (
                customer_id,
                customer.get("name", ""),
                customer.get("username", ""),
                customer.get("email", ""),
                customer.get("phone", ""),
                customer.get("website", ""),
                address.get("city", ""),
                company.get("name", "")
            )

            existing_customer = get_customer(customer_id)

            if existing_customer is None:

                insert_customer(new_data)

                inserted += 1

                log_inserted(customer_id)

                print(
                    f"Inserted customer: {customer_id}"
                )

            else:

                if existing_customer != new_data:

                    update_customer(new_data)

                    updated += 1

                    log_updated(customer_id)

                    print(
                        f"Updated customer: {customer_id}"
                    )

                else:

                    unchanged += 1

                    log_unchanged(customer_id)

                    print(
                        f"Customer unchanged: {customer_id}"
                    )

        except Exception as error:

            failed += 1

            log_error(
                f"Customer processing failed: {error}"
            )

            print("Customer processing error:", error)

    return {
        "inserted": inserted,
        "updated": updated,
        "unchanged": unchanged,
        "failed": failed
    }
