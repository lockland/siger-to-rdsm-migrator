import requests
import os
import logging


class RDStationCRMClient:
    def __init__(self, config):
        self.token = config["CRM"]["TOKEN"]
        self.url = config["CRM"]["URL"]

    def ping(self):
        response = requests.get(self.url + "/token/check?token=" + self.token)
        response.raise_for_status()

    def create_product(self, product):
        logging.info("Creating product [{}] on CRM".format(product["description"]))

        payload = {
            "product": {
                "name": product["description"],
                "description": product["completeDescription"],
                "base_price": product["acquisitionCost"],
            }
        }

        logging.debug("Product Request PAYLOAD: {}".format(payload))

        response = requests.post(
            self.url + "/products?token=" + self.token, json=payload
        )
        logging.debug("Response from CRM product API: {}".format(response.json()))

        response.raise_for_status()
        return response

    def update_product(self, product, crm_id):
        logging.info("Updating product [{}] on CRM".format(product["description"]))

        payload = {
            "product": {
                "name": product["description"],
                "description": product["completeDescription"],
                "base_price": product["acquisitionCost"] + 1000,
            }
        }

        logging.debug("Product Request PAYLOAD: {}".format(payload))

        response = requests.put(
            self.url + "/products/" + crm_id + "?token=" + self.token, json=payload
        )
        logging.debug("Response from CRM product API: {}".format(response.json()))

        response.raise_for_status()
        return response
