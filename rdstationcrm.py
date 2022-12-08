import requests
import os
import logging
import uuid
from collections import UserDict

class Payload(UserDict):
    def asdict(self):
        return self.data

class OrganizationPayload(Payload):

    def __init__(self, organization):
        self.data = {
            "organization": {
                "name": organization["name"],
                "resume": organization["longDescription"],
            }
        }

class ContactPayload(Payload):
    def __init__(self, contact, organization_id):
        emails = [{"email": value} for value in contact.values() if "@" in str(value)]

        self.data = {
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

class ProductPayload(Payload):
    def __init__(self, product):
        self.data = {
            "product": {
                "name": product["description"],
                "description": product["completeDescription"],
                "base_price": product["acquisitionCost"],
            }
        }


class RDStationCRMClient:
    def __init__(self, config):
        self.token = config["CRM"]["TOKEN"]
        self.url = config["CRM"]["URL"]
        self.dry_run = False

    def dry_run_mode(self):
        self.dry_run = True

    def ping(self):
        response = requests.get(self.url + "/token/check?token=" + self.token)
        response.raise_for_status()

    def create_product(self, product):
        logging.info("Creating product [{}] on CRM".format(product["description"]))

        payload = ProductPayload(product).asdict()

        logging.debug("Product Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Product", product)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.post(self.url + "/products?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM product API: {}".format(result))

        response.raise_for_status()
        return result

    def update_product(self, product, crm_id):
        logging.info("Updating product [{}] on CRM".format(product["description"]))

        payload = ProductPayload(product).asdict()

        logging.debug("Product Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Product", product)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.put(self.url + "/products/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM product API: {}".format(result))

        response.raise_for_status()
        return result

    def create_organization(self, organization):
        logging.info("Creating organization [{}] on CRM".format(organization["name"]))

        payload = OrganizationPayload(organization).asdict()

        logging.debug("Organization Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Organization", organization)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.post(self.url + "/organizations?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM organization API: {}".format(result))

        response.raise_for_status()
        return result

    def update_organization(self, organization, crm_id):
        logging.info("Updating organization [{}] on CRM".format(organization["name"]))

        payload = OrganizationPayload(organization).asdict()

        logging.debug("Organization Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Organization", organization)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.put(self.url + "/organizations/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM organization API: {}".format(result))

        response.raise_for_status()
        return result

    def create_contact(self, contact, organization_id):
        logging.info("Creating contact [{}] on CRM".format(contact["name"]))

        payload = ContactPayload(contact, organization_id).asdict()

        logging.debug("Contact Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Contact", contact)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.post(self.url + "/contacts?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM contact API: {}".format(result))

        response.raise_for_status()
        return result

    def update_contact(self, contact, crm_id, organization_id):
        logging.info("Updating contact [{}] on CRM".format(contact["name"]))

        payload = ContactPayload(contact, organization_id).asdict()

        logging.debug("Contact Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Contact", contact)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.put(self.url + "/contacts/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM contact API: {}".format(result))

        response.raise_for_status()
        return result
