import requests
import os
import logging

class SigerClient:

  def __init__(self, config):
    self.config = config['SIGER']
    self.headers = {"Authorization": f"Bearer {self.config['TOKEN']}" }

  def get(self, params):
    return requests.get(self.config['URL'], params=params, headers=self.headers)

  def get_products(self):
    logging.info("Reading products from Siger")
    
    params = {
      "organization": "PR1",
      "entity": "product",
      "search": "code EQ 1",
      "fields": "code, description, completeDescription, acquisitionCost",
      "page": 0
    }

    response = self.get(params)
    logging.debug("Response from product CRM API: {}".format(response.json()))
    
    response.raise_for_status()
    return response


