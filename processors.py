import logging

class ProductProcessor:
  
  def __init__(self, siger_client, crm_client, database):
    self.siger_client = siger_client
    self.crm_client = crm_client
    self.db = database

  def run(self):
    siger_result = self.siger_client.get_products().json()
    
    for product in siger_result['content']:
      try:
      #crm_result = crm_client.create_product(siger_result['content'][0]).json()
        crm_result = self.crm_client.update_product(product, "63612edae073540014f3686e").json()
      #db.save_product()

      except Exception as error:
        logging.error("could not save product")
        logging.error(error)

