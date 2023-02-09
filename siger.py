import requests
import os
import logging


class SigerClient:
    NO_CONTENT_FILTER = "code EQ 0"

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

    def get_products(self, filter=NO_CONTENT_FILTER):
        logging.info("Reading products from Siger")

        params = {
            "organization": self.organization,
            "entity": "product",
            "search": filter,
            "fields": "code, description, completeDescription, acquisitionCost, lastChangeDate, lastChangeTime",
            "sort": "lastChangeDate",
        }

        response = self.get_list(params)
        logging.debug("Response from Siger product API: {}".format(response.json()))

        response.raise_for_status()
        return response

    def get_customers(self, filter=NO_CONTENT_FILTER):
        logging.info("Reading customerContacts from Siger")

        fields = [
            "customer.code",
            "customer.name",
            "name",
            "email",
            "privateEmail",
            "cellPhoneNumber",
            "phoneNumber",
            "ative",
            "nickname",
            "lastChangeDate",
            "lastChangeTime",
        ]
        params = {
            "organization": self.organization,
            "entity": "customerContacts",
            "search": f"{filter} AND ative EQ 1",
            "fields": ", ".join(fields),
            "sort": "lastChangeDate",
        }

        response = self.get_list(params)
        logging.debug("Response from Siger customerContacts API: {}".format(response.json()))

        response.raise_for_status()
        return response

    def get_organizations(self, filter=NO_CONTENT_FILTER):
        logging.info("Reading customer(organizations) from Siger")

        fields = [
            "code",
            "name",
            "cgc",
            "formattedCgc",
            "longDescription",
            "phoneNumber",
            "phoneNumber2",
            "cellPhoneNumber",
            "addressCity",
            "addressState",
            "concept",
            "representative.code",
            "representative.description",
            "representative.abbreviation",
            "lastChangeDate",
            "lastChangeTime",
        ]

        params = {
            "organization": self.organization,
            "entity": "customer",
            "search": filter,
            "fields": ", ".join(fields),
            "sort": "lastChangeDate",
        }

        response = self.get_list(params)
        logging.debug("Response from Siger customer API: {}".format(response.json()))

        response.raise_for_status()
        return response
