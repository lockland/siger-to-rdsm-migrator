import os
import logging
import argparse
import sys
from database import Sqlite
from configparser import ConfigParser
from siger import SigerClient
from rdstationcrm import RDStationCRMClient
from processors import *

DIR = os.path.dirname(__file__)
DATABASE_PATH = f"./{DIR}/db.sqlite"
CONFIG_FILE = f"./{DIR}/config.ini"


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--entity",
        help="define which entity will be processed [products, customers, organizations]",
    )

    args = parser.parse_args()

    config = ConfigParser()
    config.read(CONFIG_FILE)

    if "stdout" == config["LOG"]["FILENAME"]:
        filename = None
    else:
        filename = config["LOG"]["FILENAME"]

    logging.basicConfig(
        level=config["LOG"].getint("LEVEL"),
        filename=filename,
        format="%(asctime)s <%(levelname)s>: %(message)s",
    )

    logging.debug(f"Database path: {DATABASE_PATH}")

    db = Sqlite(DATABASE_PATH)
    siger_client = SigerClient(config)
    crm_client = RDStationCRMClient(config)

    siger_client.ping()
    crm_client.ping()

    if "products" == args.entity:
        ProductProcessor(siger_client, crm_client, db).run()
    elif "customers" == args.entity:
        CustomerProcessor(siger_client, crm_client, db).run()
    elif "organizations" == args.entity:
        OrganizationProcessor(siger_client, crm_client, db).run()
    else:
        print("Invalid entity")
        exit()

    db.register_processing_date()
    db.close()


if __name__ == "__main__":
    main()
