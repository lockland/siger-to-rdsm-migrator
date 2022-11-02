import sqlite3
import os
import logging

"""
https://www.sqlitetutorial.net/sqlite-python/sqlite-python-select/
"""


class Sqlite:
    def __init__(self, filePath):
        if not os.path.exists(filePath):
            logging.error(f"database file [{filePath}] not found")
            exit()

        self.connection = sqlite3.connect(filePath, isolation_level=None)
        self.cur = self.connection.cursor()

    def dry_run_mode(self):
        self.begin_transaction()

    def close(self):
        self.connection.close()

    def execute(self, query, new_data=()):
        logging.info(query)
        logging.debug(f"query data: {new_data}")

        if new_data:
            return self.cur.execute(query, new_data)

        return self.cur.execute(query)

    def executemany(self, query, many_new_data):
        return self.cur.executemany(query, many_new_data)

    def begin_transaction(self):
        self.cur.execute("BEGIN TRANSACTION")

    def commit(self):
        return self.connection.commit()

    def rollback(self):
        return self.connection.rollback()

    def register_processing_date(self):
        logging.info("Registering process date")

        result = self.cur.execute("SELECT * FROM system")
        if result.fetchone():
            self.cur.execute("UPDATE system SET processed_at = datetime(CURRENT_TIMESTAMP, 'localtime')")
        else:
            self.cur.execute("INSERT INTO system (processed_at) VALUES (datetime(CURRENT_TIMESTAMP, 'localtime'))")

    def processed_at(self):
        return self.cur.execute("SELECT STRFTIME('%d/%m/%Y', processed_at), TIME(processed_at) FROM system")
