import MySQLdb
try:
    db = MySQLdb.connect(host="localhost", user="root", passwd="root")
    cursor = db.cursor()
    cursor.execute("CREATE DATABASE IF NOT EXISTS recomart_db")
    print("Database created successfully or already exists.")
except Exception as e:
    print(f"Error creating database: {e}")
