import requests
import os
import logging

class RDStationCRMClient:

  def __init__(self, config):
    self.config = config['CRM']

  def ping(self):
    response = requests.get(self.config['URL'] + "/token/check?token=" + self.config['TOKEN'])
    response.raise_for_status()


  def create_product(self, product):
    logging.info("Creating product [{}] on CRM".format(product['description']))

    payload = {
      "product": {
        "name": product['description'],
        "description": product['completeDescription'],
        "base_price": product['acquisitionCost']
      }
    }

    logging.debug("Product Request PAYLOAD: {}".format(payload))
    
    response = requests.post(self.config['URL'] + "/products?token=" + self.config['TOKEN'], json=payload)
    logging.debug("Response from product CRM API: {}".format(response.json()))

    response.raise_for_status()
    return response


