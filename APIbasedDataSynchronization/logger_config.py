
import logging
import os

os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    filename="logs/sync.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def log_inserted(customer_id):

    logging.info(
        f"Customer {customer_id} inserted"
    )


def log_updated(customer_id):

    logging.info(
        f"Customer {customer_id} updated"
    )


def log_unchanged(customer_id):

    logging.info(
        f"Customer {customer_id} unchanged"
    )


def log_error(message):

    logging.error(message)
