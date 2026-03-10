import mysql.connector
import json

def make_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="test"
    )
    return conn


def create_table(table_name):

    q = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        restaurant_id VARCHAR(150) PRIMARY KEY,
        restaurant_name VARCHAR(255),
        city_slug VARCHAR(100),
        Address VARCHAR(255),
        streetAddress VARCHAR(150),
        city VARCHAR(100),
        country VARCHAR(100),
        postalcode VARCHAR(20),
        region VARCHAR(50),
        category LONGTEXT,
        Timing LONGTEXT,
        Menu LONGTEXT
    )
    """

    conn = make_connection()
    cursor = conn.cursor()

    cursor.execute(q)

    conn.commit()
    cursor.close()
    conn.close()


def insert_batch_into_db(table_name, rows):

    if not rows:
        return

    cleaned_rows = []

    for data in rows:
        if not data.get("restaurant_id"):
            continue

        clean_data = {}

        for key, value in data.items():
            if isinstance(value, (dict, list)):
                clean_data[key] = json.dumps(value, ensure_ascii=False)
            else:
                clean_data[key] = value

        cleaned_rows.append(clean_data)

    if not cleaned_rows:
        return

    cols = list(cleaned_rows[0].keys())

    cols_str = ", ".join(cols)
    vals = ", ".join(["%s"] * len(cols))

    query = f"INSERT IGNORE INTO {table_name} ({cols_str}) VALUES ({vals})"

    data = [[row[c] for c in cols] for row in cleaned_rows]

    conn = make_connection()
    cursor = conn.cursor()
    cursor.executemany(query, data)
    conn.commit()

    cursor.close()
    conn.close()