from flask import Flask, render_template, request, redirect, url_for, session, flash, send_file
from mysql.connector import connect
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from io import BytesIO
from datetime import date, timedelta
import os
from builtins import enumerate as builtin_enumerate

app = Flask(__name__)
app.secret_key = 'your_secret_key_change_this'

db_config = {
    'host': 'localhost',
    'user': 'root',
    'passwd': '',
    'port': 3307,
    'database': 'dental_management_system'
}

def get_db_connection():
    return connect(**db_config)

# Fix enumerate in templates
@app.context_processor
def utility_processor():
    return dict(enumerate=builtin_enumerate)

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username'].upper()
    password = request.form['password']
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT User_Name, Password, Role FROM accounts WHERE User_Name = %s", (username,))
    user = cur.fetchone()
    conn.close()
    if user and user[1] == password:
        session['username'] = user[0]
        session['role'] = user[2]
        flash('Login successful!', 'success')
        return redirect(url_for('dashboard'))
    flash('Invalid credentials', 'danger')
    return redirect(url_for('index'))

@app.route('/dashboard')
def dashboard():
    if 'username' not in session:
        return redirect(url_for('index'))
    return render_template('dashboard.html', username=session['username'], today=date.today().strftime("%d %b %Y"))

@app.route('/logout')
def logout():
    session.clear()
    flash('Logged out successfully', 'success')
    return redirect(url_for('index'))

# Add Patient
@app.route('/add_patient', methods=['GET', 'POST'])
def add_patient():
    if 'username' not in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        name = request.form['name'].upper()
        age = request.form['age']
        doctor = request.form['doctor']
        phone = request.form['phone']
        address = request.form['address']
        conn = get_db_connection()
        cur = conn.cursor()
        try:
            cur.execute("INSERT INTO patient_record (Patient_Name, Age, Doctor_Conculted, Address, Phone_Number) VALUES (%s, %s, %s, %s, %s)", (name, age, doctor, address, phone))
            conn.commit()
            flash('Patient added successfully!', 'success')
        except:
            flash('Patient already exists!', 'danger')
        conn.close()
        return redirect(url_for('add_patient'))
    return render_template('add_patient.html')

# View Patients
@app.route('/view_patients')
def view_patients():
    if 'username' not in session:
        return redirect(url_for('index'))
    search = request.args.get('search', '')
    conn = get_db_connection()
    cur = conn.cursor()
    if search:
        cur.execute("SELECT Patient_Name, Age, Doctor_Conculted, Address, Phone_Number FROM patient_record WHERE Patient_Name LIKE %s OR Phone_Number LIKE %s", (f'%{search.upper()}%', f'%{search}%'))
    else:
        cur.execute("SELECT Patient_Name, Age, Doctor_Conculted, Address, Phone_Number FROM patient_record")
    patients = cur.fetchall()
    conn.close()
    return render_template('view_patients.html', patients=patients, search=search)

# Generate Bill
@app.route('/billing', methods=['GET', 'POST'])
def billing():
    if 'username' not in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        patient_name = request.form['patient_name'].upper()
        treatments = request.form.getlist('treatment')
        charges = request.form.getlist('charge')
        paid = float(request.form['paid'] or 0)
        created_by = session['username']
        
        conn = get_db_connection()
        cur = conn.cursor()
        total = 0
        for t, c in zip(treatments, charges):
            charge = float(c)
            total += charge
            cur.execute("INSERT INTO billing_record (Patient_Name, Date, Treatment, Charges, Total, Paid, Due, Created_By) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)", 
                        (patient_name, date.today().strftime("%d %b %Y"), t, charge, total, paid, total - paid, created_by))
        conn.commit()
        conn.close()
        flash('Bill generated successfully!', 'success')
        return redirect(url_for('billing'))
    return render_template('billing.html')

# View Bills List
@app.route('/view_bills')
def view_bills_list():
    if 'username' not in session:
        return redirect(url_for('index'))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT Patient_Name FROM billing_record")
    patients = [row[0] for row in cur.fetchall()]
    conn.close()
    return render_template('bill_list.html', patients=patients)

# View Bill for Patient
@app.route('/view_bills/<patient_name>')
def view_bill(patient_name):
    if 'username' not in session:
        return redirect(url_for('index'))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM billing_record WHERE Patient_Name = %s ORDER BY Bill_No", (patient_name.upper(),))
    bills = cur.fetchall()
    conn.close()
    return render_template('view_bill.html', bills=bills, patient_name=patient_name)

# Add Appointment
@app.route('/add_appointment', methods=['GET', 'POST'])
def add_appointment():
    if 'username' not in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        patient = request.form['patient'].upper()
        doctor = request.form['doctor']
        date_str = request.form['date']
        time = request.form['time']
        purpose = request.form['purpose']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO appointment_record (Patient_Name, Doctor_Name, Date, Time, Purpose) VALUES (%s, %s, %s, %s, %s)", (patient, doctor, date_str, time, purpose))
        conn.commit()
        conn.close()
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('add_appointment'))
    return render_template('add_appointment.html')

# View Appointments
@app.route('/view_appointments')
def view_appointments():
    if 'username' not in session:
        return redirect(url_for('index'))
    search = request.args.get('search', '')
    conn = get_db_connection()
    cur = conn.cursor()
    if search:
        cur.execute("SELECT * FROM appointment_record WHERE Patient_Name LIKE %s OR Purpose LIKE %s", (f'%{search.upper()}%', f'%{search}%'))
    else:
        cur.execute("SELECT * FROM appointment_record")
    appointments = cur.fetchall()
    conn.close()
    return render_template('view_appointments.html', appointments=appointments)

# Record Attendance
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():
    if 'username' not in session:
        return redirect(url_for('index'))
    if request.method == 'POST':
        emp = request.form['emp'].upper()
        date_str = request.form['date']
        status = request.form['status']
        notes = request.form['notes']
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO employee_attendance (Employee_Name, Date, Status, Notes) VALUES (%s, %s, %s, %s)", (emp, date_str, status, notes))
        conn.commit()
        conn.close()
        flash('Attendance recorded successfully!', 'success')
        return redirect(url_for('attendance'))
    return render_template('attendance.html')

# View Attendance
@app.route('/view_attendance')
def view_attendance():
    if 'username' not in session:
        return redirect(url_for('index'))
    month = request.args.get('month', date.today().strftime("%Y-%m"))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM employee_attendance WHERE Date LIKE %s ORDER BY Date", (f'{month}%',))
    attendance = cur.fetchall()
    conn.close()
    return render_template('view_attendance.html', attendance=attendance, month=month)

# Monthly Accounts
@app.route('/monthly_accounts')
def monthly_accounts():
    if 'username' not in session:
        return redirect(url_for('index'))
    month = request.args.get('month', date.today().strftime("%Y-%m"))
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(DISTINCT Patient_Name) FROM billing_record WHERE Date LIKE %s", (f'{month}%',))
    patients = cur.fetchone()[0]
    cur.execute("SELECT SUM(Charges) FROM billing_record WHERE Date LIKE %s", (f'{month}%',))
    revenue = cur.fetchone()[0] or 0
    conn.close()
    return render_template('monthly_accounts.html', patients=patients, revenue=revenue, month=month)

# PERFECT PDF ROUTE — "SRI SAI" GONE FOREVER
@app.route('/download_bill_pdf/<patient_name>')
def download_bill_pdf(patient_name):
    if 'username' not in session:
        return redirect(url_for('index'))
    
    conn = get_db_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM billing_record WHERE Patient_Name = %s ORDER BY Bill_No", (patient_name.upper(),))
    bills = cur.fetchall()
    
    cur.execute("SELECT Address, Phone_Number FROM patient_record WHERE Patient_Name = %s", (patient_name.upper(),))
    patient_info = cur.fetchone()
    patient_address = patient_info[0] if patient_info else 'Address not available'
    patient_phone = patient_info[1] if patient_info else 'Phone not available'
    
    conn.close()
    
    if not bills:
        flash('No bill found!', 'danger')
        return redirect(url_for('view_bills_list'))
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=50, leftMargin=50, topMargin=40, bottomMargin=60)
    styles = getSampleStyleSheet()
    story = []
    
    # Logo
    logo_path = os.path.join(app.static_folder, 'logo.png')
    if os.path.exists(logo_path):
        logo = Image(logo_path, width=1.2*inch, height=1.2*inch)
        logo.hAlign = 'LEFT'
        story.append(logo)
        story.append(Spacer(1, 0.1*inch))
    
    # Clinic Header
    story.append(Paragraph("<font size=18><b>The Tooth Doctor - Advanced Dental Care Centre</b></font>", ParagraphStyle('Title', alignment=1, fontSize=18)))
    story.append(Paragraph("No.9/3, First street, Thambu Swamy Nagar<br/>Near Bus Stand, Thiruverkadu<br/>Chennai, Tamil Nadu, India", styles['Normal']))
    story.append(Paragraph("+91 63690 90441 | toothdoctor.in@gmail.com", styles['Normal']))
    
    story.append(Spacer(1, 0.4*inch))
    
    # INVOICE Title
    story.append(Paragraph("<font size=28><b>INVOICE</b></font>", ParagraphStyle('Invoice', alignment=2, fontSize=28)))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Invoice Info
    invoice_num = f"INV-{bills[0][0]:06d}"
    issued = date.today().strftime("%d %b %Y")
    due = (date.today() + timedelta(days=30)).strftime("%d %b %Y")
    
    story.append(Paragraph(f"<b>Invoice Number:</b> {invoice_num}", styles['Normal']))
    story.append(Paragraph(f"<b>Date Issued:</b> {issued}", styles['Normal']))
    story.append(Paragraph(f"<b>Due Date:</b> {due}", styles['Normal']))
    
    story.append(Spacer(1, 0.3*inch))
    
    # Bill To
    story.append(Paragraph("<b>BILL TO:</b>", styles['Normal']))
    story.append(Paragraph(patient_name, styles['Normal']))
    story.append(Paragraph(patient_address, styles['Normal']))
    story.append(Paragraph(patient_phone, styles['Normal']))
    
    story.append(Spacer(1, 0.4*inch))
    
    # Items Table
    data = [['Date', 'Treatment', 'Charge (₹)', 'Running Total (₹)']]
    for bill in bills:
        data.append([bill[2], bill[3], f"{bill[4]:.2f}", f"{bill[5]:.2f}"])
    
    table = Table(data, colWidths=[1.8*inch, 3*inch, 1.6*inch, 1.6*inch])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#007BFF')),
        ('TEXTCOLOR', (0,0), (-1,0), colors.white),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE', (0,0), (-1,0), 12),
        ('BOTTOMPADDING', (0,0), (-1,0), 12),
        ('GRID', (0,0), (-1,-1), 1, colors.black),
        ('BACKGROUND', (0,1), (-1,-1), colors.white),
    ]))
    story.append(table)
    
    story.append(Spacer(1, 0.5*inch))
    
    story.append(Paragraph("Thank you for trusting us with your smile! 🦷", ParagraphStyle('Normal', alignment=1)))
    
    story.append(Spacer(1, 0.5*inch))
    
    story.append(Paragraph("Developed by Ashwin © 2025", ParagraphStyle('Normal', alignment=1, fontSize=9, textColor=colors.grey)))
    
    doc.build(story)
    buffer.seek(0)
    
    return send_file(buffer, as_attachment=True, download_name=f"Invoice_{patient_name}_{date.today().strftime('%d%m%Y')}.pdf", mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)