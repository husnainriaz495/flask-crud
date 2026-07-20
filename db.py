import pyodbc
from config import Config


def get_connection():
    return pyodbc.connect(Config.DB_CONNECTION_STRING)


def row_to_dict(cursor, row):
    columns = [column[0] for column in cursor.description]
    return dict(zip(columns, row))