import logging
import sqlite3

from requests.exceptions import HTTPError

# crm_result = {'_id': '63612edae073540014f3686e', 'name': 'RODA AUTO ALUMÍNIO 22.5*8.25', 'description': 'RODA AUTO ALUMÍNIO 22.5*8.25', 'visible': True, 'base_price': '1.00', 'created_at': '2022-11-01T11:36:10.181-03:00', 'updated_at': '2022-11-01T11:36:10.181-03:00'}
class ProductProcessor:
    def __init__(self, siger_client, crm_client, database):
        self.siger_client = siger_client
        self.crm_client = crm_client
        self.db = database

    def run(self):
        siger_result = self.siger_client.get_products().json()

        for product in siger_result["content"]:
            try:
                res = self.db.execute(
                    "SELECT * FROM products WHERE crm_id = ?", (product["code"],)
                )
                data = res.fetchone()

                siger_id, crm_id, processed_at = data if data else (None, None, None)

                if siger_id and crm_id:
                    self.crm_client.update_product(product, crm_id)
                else:
                    crm_result = self.crm_client.create_product(product).json()
                    self.db.execute(
                        "INSERT INTO products (siger_id, crm_id) VALUES (?, ?)",
                        (product["code"], crm_result["_id"]),
                    )

            except HTTPError as error:
                logging.error("could not save product")
                logging.error(error)

            except sqlite3.IntegrityError as error:
                pass
