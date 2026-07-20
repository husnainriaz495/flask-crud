import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    JWT_EXPIRY_HOURS = 24
    DATA_RETENTION_DAYS = 30

    ARCHIVE_DIR = os.path.join(BASE_DIR, "archives")
    LOG_DIR = os.path.join(BASE_DIR, "logs")
    LOG_FILE = os.path.join(LOG_DIR, "app.log")

    DB_SERVER = os.environ.get("DB_SERVER", r"DESKTOP-6M75SH0\SQLEXPRESS")
    DB_NAME = os.environ.get("DB_NAME", "day1_db")
    DB_DRIVER = os.environ.get("DB_DRIVER", "ODBC Driver 18 for SQL Server")
    DB_PORT = os.environ.get("DB_PORT", "1433")
    DB_USER = os.environ.get("DB_USER", "")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "")

    if DB_USER and DB_PASSWORD:
        # RDS
        DB_CONNECTION_STRING = (
            f"DRIVER={{{DB_DRIVER}}};"
            f"SERVER={DB_SERVER},{DB_PORT};"
            f"DATABASE={DB_NAME};"
            f"UID={DB_USER};"
            f"PWD={DB_PASSWORD};"
            "TrustServerCertificate=yes;"
        )
    else:
        # Local
        DB_CONNECTION_STRING = (
            f"DRIVER={{{DB_DRIVER}}};"
            f"SERVER={DB_SERVER};"
            f"DATABASE={DB_NAME};"
            "Trusted_Connection=yes;"
            "TrustServerCertificate=yes;"
        )