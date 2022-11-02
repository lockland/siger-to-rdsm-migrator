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
                    "SELECT siger_id, crm_id FROM products WHERE siger_id = ?",
                    (product["code"],),
                )
                data = res.fetchone()

                siger_id, crm_id = data if data else (None, None)

                if siger_id and crm_id:
                    self.crm_client.update_product(product, crm_id)
                else:
                    crm_product = self.crm_client.create_product(product)
                    self.db.execute(
                        "INSERT INTO products (siger_id, crm_id) VALUES (?, ?)",
                        (product["code"], crm_product["_id"]),
                    )

            except HTTPError as error:
                logging.error("could not save product")
                logging.error(error)

            except sqlite3.IntegrityError as error:
                pass


class CustomerProcessor:
    def __init__(self, siger_client, crm_client, database):
        self.siger_client = siger_client
        self.crm_client = crm_client
        self.db = database

    def run(self):
        siger_result = self.siger_client.get_customers().json()

        for contact in siger_result["content"]:
            try:
                res = self.db.execute(
                    "SELECT siger_id, crm_id, organization_id \
                    FROM customers WHERE siger_id = ?",
                    (contact["customer"]["code"],),
                )
                data = res.fetchone()

                siger_id, crm_id, organization_id = data if data else (None, None, None)

                if siger_id and crm_id and organization_id:
                    print("update")
                    # self.crm_client.update_product(product, crm_id)
                else:
                    crm_organization = self.crm_client.create_organization(
                        contact["customer"]
                    )
                    crm_contact = self.crm_client.create_contact(
                        contact, crm_organization["_id"]
                    )

                    self.db.execute(
                        "INSERT INTO customers (siger_id, crm_id, organization_id) VALUES (?, ?, ?)",
                        (
                            contact["customer"]["code"],
                            crm_contact["_id"],
                            crm_organization["_id"],
                        ),
                    )

            except HTTPError as error:
                logging.error("could not save contact and/or organization")
                logging.error(error)

            except sqlite3.IntegrityError as error:
                pass
