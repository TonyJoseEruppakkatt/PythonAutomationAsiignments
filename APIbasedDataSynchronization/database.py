
import sqlite3
import os

DB_PATH = "database/customers.db"


def get_connection():

    os.makedirs("database", exist_ok=True)

    return sqlite3.connect(DB_PATH)


def create_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (

            id INTEGER PRIMARY KEY,

            name TEXT,

            username TEXT,

            email TEXT,

            phone TEXT,

            website TEXT,

            city TEXT,

            company TEXT

        )
    """)

    connection.commit()

    connection.close()

    print("Database table created successfully.")


def get_customer(customer_id):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM customers WHERE id = ?",
        (customer_id,)
    )

    customer = cursor.fetchone()

    connection.close()

    return customer


def insert_customer(customer):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO customers
        (id, name, username, email, phone,
         website, city, company)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, customer)

    connection.commit()

    connection.close()


def update_customer(customer):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE customers

        SET name = ?,
            username = ?,
            email = ?,
            phone = ?,
            website = ?,
            city = ?,
            company = ?

        WHERE id = ?
    """, (
        customer[1],
        customer[2],
        customer[3],
        customer[4],
        customer[5],
        customer[6],
        customer[7],
        customer[0]
    ))

    connection.commit()

    connection.close()


def create_sync_table():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS sync_status (

            id INTEGER PRIMARY KEY,

            last_sync_time TEXT

        )
    """)

    cursor.execute("""
        INSERT OR IGNORE INTO sync_status
        (id, last_sync_time)
        VALUES (1, NULL)
    """)

    connection.commit()

    connection.close()


def get_last_sync_time():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        SELECT last_sync_time
        FROM sync_status
        WHERE id = 1
    """)

    result = cursor.fetchone()

    connection.close()

    return result[0]


def update_last_sync_time(sync_time):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        UPDATE sync_status
        SET last_sync_time = ?
        WHERE id = 1
    """, (sync_time,))

    connection.commit()

    connection.close()
