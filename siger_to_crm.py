import os
import logging
import logging.config
from database import Sqlite
from configparser import ConfigParser
from siger import SigerClient
from rdstationcrm import RDStationCRMClient


DIR = os.path.dirname(__file__)
DATABASE_PATH = f'./{DIR}/db.sqlite'
CONFIG_FILE = f'./{DIR}/config.ini'


def main():
  config = ConfigParser()
  config.read(CONFIG_FILE)

  logging.basicConfig(
    level=config['LOG'].getint('LEVEL'),
    filename= None if 'stdout' == config['LOG']['FILENAME'] else config['LOG']['FILENAME'],
    format="%(asctime)s <%(levelname)s>: %(message)s"
  )

  logging.debug(f'Database path: {DATABASE_PATH}')

  db = Sqlite(DATABASE_PATH)
  db.register_processing_date()

  siger_client = SigerClient(config)
  crm_client = RDStationCRMClient(config)

  siger_client.ping()
  crm_client.ping()

  siger_result = siger_client.get_products().json()


  try:
    crm_result = crm_client.create_product(siger_result['content'][0]).json()

  except Exception as error:
    logging.error("could not create product")
    logging.error(error)

  db.close()

if __name__ == "__main__":
  main()
