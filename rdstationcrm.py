import requests
import os
import logging
import uuid
from collections import UserDict
import datetime


class Payload(UserDict):
    def asdict(self):
        return self.data


class OrganizationPayload(Payload):
    CUSTOM_FIELDS = {
        "CNPJ/CPF": "6372980dc364f60017b983ca",
        "CIDADE": "6388ddb2869400000c1a73af",
        "UF": "637298dc6d87db000b208bb4",
        "CODE": "63911c03ceffb900104dd425",
        "TELEFONE_COMERCIAL": "63911d37a5ae57001cfcb0e2",
        "TELEFONE_COMERCIAL2": "63911d529e6cdd000c7f8d6b",
        "CELULAR": "63911d63ceffb9000c4dd50a",
        "CODIGO_CLIENTE": "63911c03ceffb900104dd425",
    }

    CONCEPTS = {
        6: "RA1",
        7: "RA2",
        8: "RA3",
        14: "RA4",
        13: "Consumidor",
    }

    def __init__(self, organization, representative=None):
        self.data = {
            "organization": {
                "name": organization["name"],
                "resume": organization["longDescription"],
                "organization_segments": [self.CONCEPTS.get(organization["concept"])],
                "organization_custom_fields": [
                    {"custom_field_id": self.CUSTOM_FIELDS["CNPJ/CPF"], "value": organization["formattedCgc"]},
                    {"custom_field_id": self.CUSTOM_FIELDS["CIDADE"], "value": organization["addressCity"]},
                    {"custom_field_id": self.CUSTOM_FIELDS["UF"], "value": organization["addressState"]},
                    {"custom_field_id": self.CUSTOM_FIELDS["TELEFONE_COMERCIAL"], "value": organization["phoneNumber"]},
                    {"custom_field_id": self.CUSTOM_FIELDS["CELULAR"], "value": organization["cellPhoneNumber"]},
                    {"custom_field_id": self.CUSTOM_FIELDS["CODIGO_CLIENTE"], "value": organization["code"]},
                    {
                        "custom_field_id": self.CUSTOM_FIELDS["TELEFONE_COMERCIAL2"],
                        "value": organization["phoneNumber2"],
                    },
                ],
            }
        }

        if representative:
            self.data["organization"]["user_id"] = representative["_id"]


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
        logging.debug("FUNC PARAMS: {}".format(self.filter_used_args(locals())))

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

    def create_organization(self, organization, representative=None):
        logging.info("Creating organization [{}] on CRM".format(organization["name"]))

        payload = OrganizationPayload(organization, representative).asdict()

        logging.debug("Organization Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Organization", organization)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.post(self.url + "/organizations?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM organization API: {}".format(result))

        response.raise_for_status()
        return result

    def update_organization(self, organization, crm_id, representative=None):
        logging.info("Updating organization [{}] on CRM".format(organization["name"]))
        logging.debug("FUNC PARAMS: {}".format(self.filter_used_args(locals())))

        payload = OrganizationPayload(organization, representative).asdict()

        logging.debug("Organization Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Organization", organization)
            return {"_id": f"fake_id_{uuid.uuid4()}"}

        response = requests.put(self.url + "/organizations/" + crm_id + "?token=" + self.token, json=payload)

        result = response.json()

        log_object = result.copy()
        del log_object["organization_segments"]
        logging.debug("Response from CRM organization API: {}".format(log_object))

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
        logging.debug("FUNC PARAMS: {}".format(self.filter_used_args(locals())))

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

    def get_won_deals(self, date=""):
        logging.info("Getting won deals")

        start_date = date if date else datetime.datetime.now().strftime("%Y-%m-%d")

        response = requests.get(
            self.url + "/deals?token=" + self.token + "&win=true&closed_at_period=true&start_date=" + start_date
        )

        result = response.json()
        logging.debug("Response from CRM deals API: {}".format(result))

        response.raise_for_status()
        return result

    def move_deal_to_stage(self, deal, deal_stage_id):
        logging.info("Moving deal to FECHAMENTO stage [{}] on CRM".format(deal["name"]))

        payload = {
            "deal_stage_id": deal_stage_id,
        }

        logging.debug("Deal Request PAYLOAD: {}".format(payload))

        if self.dry_run:
            print("Deal", deal)
            return {"_id": deal["_id"]}

        response = requests.put(self.url + "/deals/" + deal["_id"] + "?token=" + self.token, json=payload)

        result = response.json()
        logging.debug("Response from CRM deal API: {}".format(result))

        response.raise_for_status()
        return result

    def get_users(self):
        logging.info("Reading all users from CRM")

        response = requests.get(self.url + "/users?token=" + self.token)

        result = response.json()
        logging.debug("Response from CRM users API: {}".format(result))

        response.raise_for_status()
        return result["users"]

    def filter_used_args(self, args):
        args.pop("self")
        return args
