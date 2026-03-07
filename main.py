from db_config import create_table, insert_batch_into_db
from abstract import read_data, parser
import time
import sys

TABLE_NAME = "restaurant"
BATCH_SIZE = 500
def main(start=None, end=None):
    file_path = r"C:\Users\vishal.mistry\Downloads\Uber_eatsPDP\PDP"
    create_table(TABLE_NAME)
    batch        = []
    total_parsed = 0
    total_failed = 0

    for raw in read_data(file_path, start, end):
        try:
            result = parser(raw)
            batch.append(result)
            total_parsed += 1

            if len(batch) >= BATCH_SIZE:
                insert_batch_into_db(TABLE_NAME, batch)
                batch = []

        except Exception as e:
            total_failed += 1

    if batch:
        insert_batch_into_db(TABLE_NAME, batch)

if __name__ == "__main__":
    start = int(sys.argv[1]) if len(sys.argv) > 1 else None
    end   = int(sys.argv[2]) if len(sys.argv) > 2 else None
    st = time.time()
    main(start, end)
    ed = time.time()
    print(f"Time taken: {ed - st:.2f}s")