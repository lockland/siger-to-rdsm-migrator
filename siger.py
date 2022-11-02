import requests
import os
import logging


class SigerClient:
    def __init__(self, config):
        self.token = config["SIGER"]["TOKEN"]
        self.url = config["SIGER"]["URL"]
        self.organization = config["SIGER"]["ORGANIZATION"]
        self.headers = {"Authorization": f"Bearer {self.token}"}

    def ping(self):
        params = {
            "organization": self.organization,
            "entity": "product",
            "search": "code LT 1000",
        }

        response = self.get_one(params)
        response.raise_for_status()

    def get_list(self, params):
        return requests.get(self.url + "/get-list", params=params, headers=self.headers)

    def get_one(self, params):
        return requests.get(self.url + "/get-one", params=params, headers=self.headers)

    def get_products(self):
        logging.info("Reading products from Siger")

        params = {
            "organization": self.organization,
            "entity": "product",
            "search": "code EQ 1",
            "fields": "code, description, completeDescription, acquisitionCost",
            "page": 0,
        }

        response = self.get_list(params)
        logging.debug("Response from Siger product API: {}".format(response.json()))

        response.raise_for_status()
        return response

    def get_customers(self):
        logging.info("Reading customerContacts from Siger")

        fields = [
            "customer.code",
            "name",
            "email",
            "privateEmail",
            # "birthDate",
            "cellPhoneNumber",
            "phoneNumber",
            "ative",
            "nickname",
        ]
        params = {
            "organization": self.organization,
            "entity": "customerContacts",
            "search": "customer.code EQ 1 AND ative EQ 1",
            "fields": ", ".join(fields),
        }

        response = self.get_list(params)
        logging.debug("Response from Siger customerContacts API: {}".format(response.json()))

        response.raise_for_status()
        return response

    def get_organizations(self):
        logging.info("Reading customer(organizations) from Siger")

        params = {
            "organization": self.organization,
            "entity": "customer",
            "search": "code EQ 1",
            "fields": "name, code, longDescription",
        }

        response = self.get_list(params)
        logging.debug("Response from Siger customer API: {}".format(response.json()))

        response.raise_for_status()
        return response
