#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import logging
import argparse
import sys
import datetime
from database import Sqlite
from configparser import ConfigParser
from siger import SigerClient
from rdstationcrm import RDStationCRMClient
from processors import *

DIR = os.path.realpath(os.path.dirname(__file__))

parser = argparse.ArgumentParser()

parser.add_argument(
    "--entity",
    help="define which entity will be processed",
    choices=["products", "customers", "organizations", "organizations:customers"],
)

parser.add_argument("--all", help="process all entities sequentially", action="store_true")
parser.add_argument("--dry-run", help="test mode to help debuging without alter any platform", action="store_true")
parser.add_argument("--update-funil", help="move sold oportunities on CRM to the final stage", action="store_true")
parser.add_argument("--date", help="date to start processing example: 01/12/2022")
parser.add_argument("--time", help="time to start processing example: 14:20:01")
parser.add_argument("--config", help="set config file path default: config.ini", default=f"{DIR}/config.ini")

args = parser.parse_args()


def process_all_entities(siger_client, crm_client, db, process_datetime):
    res = "y" if args.all else input("Do you really want to import all entities? (N/y)")

    if "y" != res.lower():
        exit()

    logging.info("Processing entities...")
    ProductProcessor(siger_client, crm_client, db).run(process_datetime)
    OrganizationProcessor(siger_client, crm_client, db).run(process_datetime)
    CustomerProcessor(siger_client, crm_client, db).run(process_datetime)


def config_file_exists(file_path):
    if not os.path.exists(file_path):
        logging.error(f"config file [{file_path}] not found")
        exit()


def main():

    start_time = datetime.datetime.now()

    config_file_exists(args.config)
    config = ConfigParser()
    config.read(args.config)

    if "stdout" == config["LOG"]["FILENAME"]:
        filename = None
    else:
        filename = config["LOG"]["FILENAME"]

    logging.basicConfig(
        level=getattr(logging, config["LOG"]["LEVEL"].upper()),
        filename=filename,
        format="%(asctime)s <%(levelname)s>: %(message)s",
    )

    logging.debug(f"Database path: {DIR}/{config['DATABASE']['FILE_PATH']}")

    db = Sqlite(f"{DIR}/{config['DATABASE']['FILE_PATH']}")
    siger_client = SigerClient(config)
    crm_client = RDStationCRMClient(config)

    process_datetime = () if not (args.date and args.time) else (args.date, args.time)

    if args.dry_run:
        db.dry_run_mode()
        crm_client.dry_run_mode()

    if args.update_funil:
        crm_client.ping()
        DealsProcessor(crm_client).run(process_datetime)
        exit()

    siger_client.ping()
    crm_client.ping()

    if "products" == args.entity:
        ProductProcessor(siger_client, crm_client, db).run(process_datetime)
    elif "customers" == args.entity:
        CustomerProcessor(siger_client, crm_client, db).run(process_datetime)
    elif "organizations" == args.entity:
        OrganizationProcessor(siger_client, crm_client, db).run(process_datetime)
    elif "organizations:customers" == args.entity:
        OrganizationProcessor(siger_client, crm_client, db).run(process_datetime)
        CustomerProcessor(siger_client, crm_client, db).run(process_datetime)
    else:
        process_all_entities(siger_client, crm_client, db, process_datetime)

    db.register_processing_date(start_time)
    db.close()


if __name__ == "__main__":
    main()
