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
  params = {
    "organization": "PR1",
    "entity": "product",
    "search": "code EQ 3",
    "fields": "code, description",
    "page": 0
  }

  #status_code = 200
  content = []
  #while status_code == 200:
  r = siger_client.get(params)
  #  status_code = r.status_code
  #  params['page'] = params['page'] + 1
  result = r.json()
  content = content + result['content']


  logging.debug(content)
  db.close()

if __name__ == "__main__":
  main()
