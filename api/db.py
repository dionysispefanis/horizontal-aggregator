import os

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row

# Reads the settings from the .env file
load_dotenv()


# Opens a connection to the database
# From this computer the port is 5433, inside Docker it will be db:5432
def connect() -> psycopg.Connection:
    return psycopg.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5433"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD"),
        dbname=os.getenv("POSTGRES_DB"),
        row_factory=dict_row,
    )