import mysql.connector
from mysql.connector import Error

# Database connection
conn = mysql.connector.connect(
    host='localhost',
    user='root',
    passwd='manager',
    database='dental_management_system'
)
cur = conn.cursor()

print("Creating treatment_plan table for ongoing treatments...\n")

try:
    cur.execute('''
    CREATE TABLE treatment_plan (
        Plan_ID INT PRIMARY KEY AUTO_INCREMENT,
        Patient_Name VARCHAR(50),
        Treatment_Type VARCHAR(100),
        Start_Date VARCHAR(20),
        Status VARCHAR(10) DEFAULT 'Open',  -- 'Open' or 'Closed'
        Notes TEXT,
        Close_Date VARCHAR(20)
    )
    ''')
    print("- treatment_plan table created successfully!")
except Error as e:
    if e.errno == 1050:  # Table already exists
        print("- treatment_plan table already exists")
    else:
        print(f"- Error creating treatment_plan table: {e}")

print("\nTreatment plan table is ready!")
print("You can now use it for ongoing treatments (e.g., multi-stage tooth surgery).")

conn.commit()
conn.close()