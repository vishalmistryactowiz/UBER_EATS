from db_config import create_table, insert_batch_into_db
from abstract import read_data, parser
import time
from threading import Thread

TABLE_NAME = "uber_rest"
BATCH_SIZE = 500
FILE_PATH = r"C:\Users\vishal.mistry\Downloads\Uber_eatsPDP\PDP"

def main(start=None, end=None):
    batch = []
    total_parsed = 0
    total_failed = 0
    for raw in read_data(FILE_PATH, start, end):
        try:
            result = parser(raw)
            batch.append(result)
            total_parsed += 1

            if len(batch) >= BATCH_SIZE:
                insert_batch_into_db(TABLE_NAME, batch)
                batch = []

        except Exception as e:
            print(f"Parser error: {e}")
            total_failed += 1

    if batch:
        insert_batch_into_db(TABLE_NAME, batch)

    print(f"Thread finished | Parsed: {total_parsed} | Failed: {total_failed}")

if __name__ == "__main__":
    create_table(TABLE_NAME)
    threads = []
    step = 10000
    total_files = 130000
    start_time = time.time()
    for r in range(0,total_files,step):
        end = r + step
        t = Thread(target=main, args=(r,end))
        threads.append(t)
        t.start()

    for t in threads:
        t.join()
    end_time = time.time()

    print(f"\nTotal Time taken: {end_time - start_time:.2f} seconds")