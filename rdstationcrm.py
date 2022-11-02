import requests
import os
import logging
import functools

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

        response = requests.post(self.url + "/products?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM product API: {}".format(result))

        response.raise_for_status()
        return result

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

        response = requests.put(self.url + "/products/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM product API: {}".format(result))

        response.raise_for_status()
        return result

    def create_organization(self, organization):
        logging.info("Creating organization [{}] on CRM".format(organization["name"]))

        payload = {
            "organization": {
                "name": organization["name"],
                "resume": organization["longDescription"],
            }
        }

        logging.debug("Organization Request PAYLOAD: {}".format(payload))

        response = requests.post(self.url + "/organizations?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM organization API: {}".format(result))

        response.raise_for_status()
        return result

    def update_organization(self, organization, crm_id):
        logging.info("Updating organization [{}] on CRM".format(organization["name"]))

        payload = {
            "organization": {
                "name": organization["name"],
                "resume": organization["longDescription"],
            }
        }

        logging.debug("Organization Request PAYLOAD: {}".format(payload))

        response = requests.put(self.url + "/organizations/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM organization API: {}".format(result))

        response.raise_for_status()
        return result

    def create_contact(self, contact, organization_id):
        logging.info("Creating contact [{}] on CRM".format(contact["name"]))

        emails = functools.reduce(
            lambda acc, value: acc + ([{"email": value}] if "@" in str(value) else []),
            contact.values(),
            [],
        )

        payload = {
            "contact": {
                "name": contact["name"],
                "organization_id": organization_id,
                "emails": emails,
                "phones": [
                    {"phone": contact["cellPhoneNumber"]},
                    {"phone": contact["phoneNumber"]},
                ],
            }
        }

        logging.debug("Contact Request PAYLOAD: {}".format(payload))

        response = requests.post(self.url + "/contacts?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM contact API: {}".format(result))

        response.raise_for_status()
        return result
    
    def update_contact(self, contact, crm_id, organization_id):
        logging.info("Updating contact [{}] on CRM".format(contact["name"]))

        emails = functools.reduce(
            lambda acc, value: acc + ([{"email": value}] if "@" in str(value) else []),
            contact.values(),
            [],
        )

        payload = {
            "contact": {
                "name": contact["name"],
                "contact_id": organization_id,
                "emails": emails,
                "phones": [
                    {"phone": contact["cellPhoneNumber"]},
                    {"phone": contact["phoneNumber"]},
                ],
            }
        }

        logging.debug("Contact Request PAYLOAD: {}".format(payload))

        response = requests.put(self.url + "/contacts/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM contact API: {}".format(result))

        response.raise_for_status()
        return result
