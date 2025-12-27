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

print("Adding Paid and Due columns to billing_record table...\n")

# Add Paid column
try:
    cur.execute("ALTER TABLE billing_record ADD COLUMN Paid DECIMAL(10,2) DEFAULT 0")
    print("- Paid column added successfully")
except Error as e:
    if e.errno == 1060:  # Column already exists
        print("- Paid column already exists")
    else:
        print(f"- Error adding Paid column: {e}")

# Add Due column
try:
    cur.execute("ALTER TABLE billing_record ADD COLUMN Due DECIMAL(10,2) DEFAULT 0")
    print("- Due column added successfully")
except Error as e:
    if e.errno == 1060:  # Column already exists
        print("- Due column already exists")
    else:
        print(f"- Error adding Due column: {e}")

print("\nPaid and Due columns are now ready in billing_record!")
print("You can safely run your main app: python app.py")

conn.commit()
conn.close()