import mysql.connector
from mysql.connector import Error

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    passwd='',          # empty if no password
    database='dental_management_system'
)
cur = conn.cursor()

print("Fixing appointment_record table...\n")

# Create if not exists
try:
    cur.execute('''
    CREATE TABLE IF NOT EXISTS appointment_record (
        Appointment_ID INT PRIMARY KEY AUTO_INCREMENT,
        Patient_Name VARCHAR(50),
        Doctor_Name VARCHAR(50),
        Date VARCHAR(20),
        Time VARCHAR(10),
        Purpose VARCHAR(100)
    )
    ''')
    print("- appointment_record table ready")
except Error as e:
    print(f"- Error: {e}")

conn.commit()
conn.close()