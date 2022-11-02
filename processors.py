import logging
import sqlite3

from requests.exceptions import HTTPError

FILTER_TEMPLATE = 'lastChangeDate GT "{}" AND lastChangeTime GT "{}"'


class Filter:
    def __init__(self, database, datetime):
        date, time = datetime or database.processed_at().fetchone()
        self.filter = FILTER_TEMPLATE.format(date, time.replace(":", ""))

    def __str__(self):
        return self.filter


class ProductProcessor:
    def __init__(self, siger_client, crm_client, database):
        self.siger_client = siger_client
        self.crm_client = crm_client
        self.db = database

    def run(self, datetime=()):
        siger_result = self.siger_client.get_products(Filter(self.db, datetime)).json()

        for product in siger_result["content"]:
            try:
                self.process(product)
            except HTTPError as error:
                logging.error("could not save product")
                logging.error(error)
            except sqlite3.IntegrityError as error:
                pass

    def process(self, product):
        res = self.db.execute("SELECT id, crm_id FROM products WHERE id = ?", (product["code"],))
        data = res.fetchone()

        siger_id, crm_id = data if data else (None, None)

        # TODO: REMOVE THESE LINES ON PRODUCTION
        print(product)
        return

        if siger_id and crm_id:
            self.crm_client.update_product(product, crm_id)
        else:
            crm_product = self.crm_client.create_product(product)
            self.db.execute("INSERT INTO products (id, crm_id) VALUES (?, ?)", (product["code"], crm_product["_id"]))


class CustomerProcessor:
    def __init__(self, siger_client, crm_client, database):
        self.siger_client = siger_client
        self.crm_client = crm_client
        self.db = database

    def run(self, datetime=()):
        siger_result = self.siger_client.get_customers(Filter(self.db, datetime)).json()

        for contact in siger_result["content"]:
            try:
                self.process(contact)
            except HTTPError as error:
                logging.error("could not save contact")
                logging.error(error)

            except sqlite3.IntegrityError as error:
                pass

    def process(self, contact):
        res = self.db.execute(
            """
            SELECT c.customer_code, c.crm_id, org.crm_id as organization_id
            FROM organizations as org
                LEFT JOIN customers as c
            WHERE org.id = ?
            """,
            (contact["customer"]["code"],),
        )
        data = res.fetchone()

        customer_code, crm_id, organization_id = data if data else (None, None, None)

        # TODO: REMOVE THESE LINES ON PRODUCTION
        print(contact)
        return

        if not organization_id:
            logging.error("organization_id not found customer_code [{}]".format(contact["customer"]["code"]))
            return

        if customer_code and crm_id:
            self.crm_client.update_contact(contact, crm_id, organization_id)
        else:
            crm_contact = self.crm_client.create_contact(contact, organization_id)

            self.db.execute(
                "INSERT INTO customers (customer_code, crm_id) VALUES (?, ?)",
                (
                    contact["customer"]["code"],
                    crm_contact["_id"],
                ),
            )


class OrganizationProcessor:
    def __init__(self, siger_client, crm_client, database):
        self.siger_client = siger_client
        self.crm_client = crm_client
        self.db = database

    def run(self, datetime=()):
        siger_result = self.siger_client.get_organizations(Filter(self.db, datetime)).json()

        for organization in siger_result["content"]:
            try:
                self.process(organization)
            except HTTPError as error:
                logging.error("could not save organization")
                logging.error(error)

            except sqlite3.IntegrityError as error:
                pass

    def process(self, organization):
        res = self.db.execute("SELECT id, crm_id FROM organizations WHERE id = ?", (organization["code"],))
        data = res.fetchone()

        id, crm_id = data if data else (None, None)

        # TODO: REMOVE THESE LINES ON PRODUCTION
        print(organization)
        return

        if id and crm_id:
            self.crm_client.update_organization(organization, crm_id)
        else:
            crm_organization = self.crm_client.create_organization(organization)
            self.db.execute(
                "INSERT INTO organizations (id, crm_id) VALUES (?, ?)",
                (
                    organization["code"],
                    crm_organization["_id"],
                ),
            )
