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

def create_table(table_name: str):
    q = f"""
       CREATE TABLE IF NOT EXISTS {table_name} (
        Name  varchar(50) NOT NULL,
        U_id  varchar(150),
        city_slug  varchar(25),
        Address  LONGTEXT,
        category  LONGTEXT,
        category_links  LONGTEXT,
        Timing  LONGTEXT,
        Menu LONGTEXT
    )
    """
    conn = make_connection()
    cursor = conn.cursor()
    cursor.execute(q)
    conn.commit()

def insert_into_db(table_name: str, data: dict):
    clean_data = {}

    for key, value in data.items():
        if isinstance(value, (dict, list)):
            clean_data[key] = json.dumps(value)
        else:
            clean_data[key] = value

    cols = ",".join(clean_data.keys())
    vals = ",".join(["%s"] * len(clean_data))
    q = f"INSERT IGNORE INTO {table_name} ({cols}) VALUES ({vals})"

    conn = make_connection()
    cursor = conn.cursor()
    cursor.execute(q, tuple(clean_data.values()))
    conn.commit()
    cursor.close()
    conn.close()