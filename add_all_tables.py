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

print("Adding/updating tables and columns safely...\n")

# 1. Patient History Table
try:
    cur.execute('''
    CREATE TABLE patient_history (
        ID INT PRIMARY KEY AUTO_INCREMENT,
        Patient_Name VARCHAR(50),
        Visit_Date VARCHAR(20),
        Treatment VARCHAR(100),
        Notes TEXT,
        Created_Date VARCHAR(20)
    )
    ''')
    print("- patient_history table created")
except Error as e:
    if e.errno == 1050:  # Table already exists
        print("- patient_history table already exists")
    else:
        print(f"- Error creating patient_history: {e}")

# 2. Employee Attendance Table
try:
    cur.execute('''
    CREATE TABLE employee_attendance (
        ID INT PRIMARY KEY AUTO_INCREMENT,
        Employee_Name VARCHAR(50),
        Date VARCHAR(20),
        Status VARCHAR(20) DEFAULT 'Present',
        Notes TEXT
    )
    ''')
    print("- employee_attendance table created")
except Error as e:
    if e.errno == 1050:
        print("- employee_attendance table already exists")
    else:
        print(f"- Error creating employee_attendance: {e}")

# 3. Add Role column to accounts table (safe)
try:
    cur.execute("ALTER TABLE accounts ADD COLUMN Role VARCHAR(20) DEFAULT 'reception'")
    print("- Role column added to accounts")
except Error as e:
    if e.errno == 1060:  # Column already exists
        print("- Role column already exists in accounts")
    else:
        print(f"- Error adding Role column: {e}")

# 4. Add Created_By column to billing_record
try:
    cur.execute("ALTER TABLE billing_record ADD COLUMN Created_By VARCHAR(50)")
    print("- Created_By column added to billing_record")
except Error as e:
    if e.errno == 1060:
        print("- Created_By column already exists in billing_record")
    else:
        print(f"- Error adding Created_By: {e}")

# 5. Ensure Paid and Due columns exist
try:
    cur.execute("ALTER TABLE billing_record ADD COLUMN Paid DECIMAL(10,2) DEFAULT 0")
    print("- Paid column added/ensured")
except Error as e:
    if e.errno == 1060:
        print("- Paid column already exists")
    else:
        print(f"- Error with Paid: {e}")

try:
    cur.execute("ALTER TABLE billing_record ADD COLUMN Due DECIMAL(10,2) DEFAULT 0")
    print("- Due column added/ensured")
except Error as e:
    if e.errno == 1060:
        print("- Due column already exists")
    else:
        print(f"- Error with Due: {e}")

print("\nAll tables and columns are now ready!")
print("You can safely run: python app.py")

conn.commit()
conn.close()