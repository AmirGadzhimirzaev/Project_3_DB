import os
from configparser import ConfigParser
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).parent.parent
DATA_FILE = ROOT_DIR / 'data' / 'hh_data.json'
DB_INI = ROOT_DIR / 'database.ini'
PATH_TO_ENV = ROOT_DIR / '.env'

load_dotenv(override=True)

db_name = os.getenv('db_name')
user_agent = os.getenv('user_agent')
client_id = os.getenv('client_id')
client_secret = os.getenv('client_secret')


def config(filename=DB_INI, section='postgresql'):
    parser = ConfigParser()
    parser.read(filename)
    db = {}
    if parser.has_section(section):
        params = parser.items(section)
        for param in params:
            db[param[0]] = param[1]
    else:
        raise Exception(
            'Section {0} is not found in the {1} file.'.format(section, filename)
        )

    return db
