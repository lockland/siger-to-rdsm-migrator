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
  #status_code = 200
  content = []
  #while status_code == 200:
  siger_result = siger_client.get_products().json()
  #  status_code = r.status_code
  #  params['page'] = params['page'] + 1

  crm_client = RDStationCRMClient(config)

  try:
    crm_result = crm_client.create_product(siger_result['content'][0]).json()
    logging.debug(crm_result)
  except Exception as error:
    logging.error("could not create product")
    logging.error(error)

  db.close()

if __name__ == "__main__":
  main()
