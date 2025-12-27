import mysql.connector
from mysql.connector import Error

try:
    # First connect without database to create it
    conn = mysql.connector.connect(
    host='localhost',
    user='root',
    passwd='',          # empty
    port=3307           # ADD THIS LINE
)
    cur = conn.cursor()
    
    print("Creating database dental_management_system...")
    cur.execute("CREATE DATABASE IF NOT EXISTS dental_management_system")
    cur.execute("USE dental_management_system")
    print("- Database ready!")
    
    # Now create all tables
    tables = [
        """
        CREATE TABLE accounts (
            User_Name VARCHAR(50) PRIMARY KEY,
            Password VARCHAR(50),
            Role VARCHAR(20) DEFAULT 'reception'
        )
        """,
        """
        CREATE TABLE patient_record (
            Patient_Name VARCHAR(50) PRIMARY KEY,
            Age INT,
            Doctor_Conculted VARCHAR(50),
            Address VARCHAR(200),
            Phone_Number VARCHAR(15)
        )
        """,
        """
        CREATE TABLE billing_record (
            Bill_No INT PRIMARY KEY AUTO_INCREMENT,
            Patient_Name VARCHAR(50),
            Date VARCHAR(20),
            Treatment VARCHAR(100),
            Charges DECIMAL(10,2),
            Total DECIMAL(10,2),
            Paid DECIMAL(10,2) DEFAULT 0,
            Due DECIMAL(10,2) DEFAULT 0,
            Created_By VARCHAR(50)
        )
        """,
        """
        CREATE TABLE appointment_record (
            Appointment_ID INT PRIMARY KEY AUTO_INCREMENT,
            Patient_Name VARCHAR(50),
            Doctor_Name VARCHAR(50),
            Date VARCHAR(20),
            Time VARCHAR(10),
            Purpose VARCHAR(100)
        )
        """,
        """
        CREATE TABLE patient_history (
            ID INT PRIMARY KEY AUTO_INCREMENT,
            Patient_Name VARCHAR(50),
            Visit_Date VARCHAR(20),
            Treatment VARCHAR(100),
            Notes TEXT,
            Created_Date VARCHAR(20)
        )
        """,
        """
        CREATE TABLE employee_attendance (
            ID INT PRIMARY KEY AUTO_INCREMENT,
            Employee_Name VARCHAR(50),
            Date VARCHAR(20),
            Status VARCHAR(20) DEFAULT 'Present',
            Notes TEXT
        )
        """,
        """
        CREATE TABLE treatment_plan (
            Plan_ID INT PRIMARY KEY AUTO_INCREMENT,
            Patient_Name VARCHAR(50),
            Treatment_Type VARCHAR(100),
            Start_Date VARCHAR(20),
            Status VARCHAR(10) DEFAULT 'Open',
            Notes TEXT,
            Close_Date VARCHAR(20)
        )
        """,
    ]
    
    for table_sql in tables:
        cur.execute(table_sql)
    
    # Add default admin
    cur.execute("INSERT IGNORE INTO accounts (User_Name, Password, Role) VALUES ('ADMIN', 'ADMIN', 'admin')")
    
    print("- All tables created!")
    print("- Default admin login: ADMIN / ADMIN")
    
    conn.commit()

except Error as e:
    print(f"Error: {e}")
    if e.errno == 1045:
        print("Access denied — make sure MySQL is running and root has no password")
    elif e.errno == 1049:
        print("Database issue — try restarting XAMPP")
    else:
        print("Unknown error — try skip-grant-tables method")

finally:
    if conn.is_connected():
        cur.close()
        conn.close()