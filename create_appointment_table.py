import mysql.connector
from mysql.connector import Error

conn = mysql.connector.connect(
    host='localhost',
    user='root',
    passwd='',          # empty if no password
    database='dental_management_system'
)
cur = conn.cursor()

print("Creating appointment_record table...\n")

try:
    cur.execute('''
    CREATE TABLE appointment_record (
        Appointment_ID INT PRIMARY KEY AUTO_INCREMENT,
        Patient_Name VARCHAR(50),
        Doctor_Name VARCHAR(50),
        Date VARCHAR(20),
        Time VARCHAR(10),
        Purpose VARCHAR(100)
    )
    ''')
    print("- appointment_record table created successfully!")
except Error as e:
    if e.errno == 1050:
        print("- appointment_record table already exists")
    else:
        print(f"- Error: {e}")

conn.commit()
conn.close()