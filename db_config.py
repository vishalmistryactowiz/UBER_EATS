import mysql.connector
import json

def make_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="uber_eats"
    )
    return conn

def create_table(table_name):
    q = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        restaurant_id VARCHAR(150) PRIMARY KEY,
        restaurant_name VARCHAR(255),
        city_slug VARCHAR(100),
        Address VARCHAR(100),
        streetAddress VARCHAR(50),
        city VARCHAR(30),
        country VARCHAR(30),
        postalcode VARCHAR(10),
        region VARCHAR(10),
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
        print("No data to insert.")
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

    cols = list(cleaned_rows[0].keys())
    cols_str = ", ".join(cols)
    vals = ", ".join(["%s"] * len(cols))
    q = f"INSERT IGNORE INTO {table_name} ({cols_str}) VALUES ({vals})"
    data = [[row[c] for c in cols] for row in cleaned_rows]

    conn   = make_connection()
    cursor = conn.cursor()
    cursor.executemany(q, data)
    conn.commit()
    cursor.close()
    conn.close()