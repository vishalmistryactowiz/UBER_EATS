from db_config import create_table,insert_into_db
from abstract import read_data,parser

TABLE_NAME = 'uber'
def main():
    file_path ="data.json"
    s = read_data(file_path)
    a =parser(s)
    create_table(TABLE_NAME)
    insert_into_db(TABLE_NAME,a)
    # wr(a)

main()