import logging
import sqlite3
import datetime

from requests.exceptions import HTTPError


def error_check(process_fn):
    def wrapper(ref, entity):
        try:
            process_fn(ref, entity)
        except HTTPError as error:
            response_json = error.response.json()
            logging.error("could not save entity on {}".format(ref.__class__.__name__))
            logging.error(f"{error} ERRORS: {response_json['errors']}")
        except sqlite3.IntegrityError as error:
            pass

    return wrapper


class Filter:

    FILTER_TEMPLATE = '(lastChangeDate EQ "{}" AND lastChangeTime GT {}) OR lastChangeDate GTE "{}"'

    def __init__(self, database, process_datetime):
        date, time = process_datetime or database.processed_at().fetchone()
        next_date = self.increment_days(date, days=1)
        self.filter = self.FILTER_TEMPLATE.format(date, time.replace(":", ""), next_date)
        logging.info(f"Filter: {self.filter}")

    def increment_days(self, date, days=0):
        format = "%d/%m/%Y"
        datetime_obj = datetime.datetime.strptime(date, format)
        next_date = datetime_obj + datetime.timedelta(days=days)
        return next_date.strftime(format)

    def __str__(self):
        return self.filter


class ProductProcessor:
    def __init__(self, siger_client, crm_client, database):
        self.siger_client = siger_client
        self.crm_client = crm_client
        self.db = database

    def run(self, process_datetime=()):
        siger_result = self.siger_client.get_products(Filter(self.db, process_datetime)).json()

        for product in siger_result["content"]:
            self.process(product)

    @error_check
    def process(self, product):
        res = self.db.execute("SELECT id, crm_id FROM products WHERE id = ?", (product["code"],))
        data = res.fetchone()

        siger_id, crm_id = data if data else (None, None)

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

    def run(self, process_datetime=()):
        siger_result = self.siger_client.get_customers(Filter(self.db, process_datetime)).json()

        for contact in siger_result["content"]:
            self.process(contact)

    @error_check
    def process(self, contact):
        if "." == contact["name"]:
            logging.warning("Dirty result")
            return

        res = self.db.execute(
            """
            SELECT c.customer_code, c.crm_id, org.crm_id as organization_id
            FROM organizations as org
                LEFT JOIN customers as c
                    ON (org.id == c.customer_code)
            WHERE org.name = ? OR org.id = ?
            LIMIT 1
            """,
            (
                contact["customer"]["name"],
                contact["customer"]["code"],
            ),
        )
        data = res.fetchone()

        customer_code, crm_id, organization_id = data if data else (None, None, None)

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

    def run(self, process_datetime=()):
        siger_result = self.siger_client.get_organizations(Filter(self.db, process_datetime)).json()
        self.users = self.crm_client.get_users()

        for organization in siger_result["content"]:
            self.process(organization)

    @error_check
    def process(self, organization):
        res = self.db.execute("SELECT id, crm_id FROM organizations WHERE id = ?", (organization["code"],))
        data = res.fetchone()

        id, crm_id = data if data else (None, None)
        representative = self.find_crm_representative(organization["representative"])

        if id and crm_id:
            self.crm_client.update_organization(organization, crm_id, representative)
            self.db.execute(
                "UPDATE organizations SET name = ? WHERE id = ?",
                (
                    organization["name"],
                    organization["code"],
                ),
            )
        else:
            crm_organization = self.crm_client.create_organization(organization, representative)
            self.db.execute(
                "INSERT INTO organizations (id, crm_id, name) VALUES (?, ?, ?)",
                (
                    organization["code"],
                    crm_organization["_id"],
                    organization["name"],
                ),
            )

    def find_crm_representative(self, representative=None):
        if representative:
            return next((user for user in self.users if representative["email"] == user["email"]), None)


class DealsProcessor:
    FECHAMENTO_STAGE_ID = "63729c58dd7c670022ec94c4"

    def __init__(self, crm_client):
        self.crm_client = crm_client

    def run(self, process_datetime=()):
        start_date = ""

        if process_datetime:
            start_date = datetime.datetime.strptime(process_datetime[0], "%d/%m/%Y").strftime("%Y-%m-%d")

        result = self.crm_client.get_won_deals(start_date)
        deals = self.filter_deals_on_last_stage(result["deals"])

        for deal in deals:
            self.process(deal)

    @error_check
    def process(self, deal):
        self.crm_client.move_deal_to_stage(deal, self.FECHAMENTO_STAGE_ID)

    def filter_deals_on_last_stage(self, api_result):
        return [deal for deal in api_result if deal["deal_stage"]["id"] != self.FECHAMENTO_STAGE_ID]
