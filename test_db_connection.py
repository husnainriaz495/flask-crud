import pyodbc
from config import Config

try:
    conn = pyodbc.connect(Config.DB_CONNECTION_STRING)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    rows = cursor.fetchall()

    for row in rows:
        print(row)

    conn.close()
    print("Connection successful.")

except pyodbc.Error as e:
    print("Connection failed:", e)