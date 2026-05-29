from flask import Flask, render_template, request, redirect, url_for, session
from db import get_connection
from functools import wraps

app = Flask("vehicle_rental_system")
app.secret_key = 'vehiclerental2025'

# =============================
# DECORATORS (Page Protection)
# =============================

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        if session['role'] != 'admin':
            return redirect(url_for('customer_dashboard'))
        return f(*args, **kwargs)
    return decorated

def customer_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user' not in session:
            return redirect(url_for('login'))
        if session['role'] != 'customer':
            return redirect(url_for('vehicles'))
        return f(*args, **kwargs)
    return decorated

# =============================
# LOGIN / LOGOUT
# =============================

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        if session['role'] == 'admin':
            return redirect(url_for('vehicles'))
        else:
            return redirect(url_for('customer_dashboard'))

    error = None
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute(
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            session['user'] = user['email']
            session['role'] = user['role']
            session['user_id'] = user['user_id']
            if user['customer_id']:
                session['customer_id'] = user['customer_id']
            if user['role'] == 'admin':
                return redirect(url_for('vehicles'))
            else:
                return redirect(url_for('customer_dashboard'))
        else:
            error = 'Invalid email or password!'

    return render_template('login.html', error=error)


@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


# =============================
# CUSTOMER DASHBOARD
# =============================

@app.route('/my-dashboard')
@customer_required
def customer_dashboard():
    cust_id = session.get('customer_id')
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.*, v.brand, v.model
        FROM rentals r
        JOIN vehicles v ON r.vehicle_id = v.vehicle_id
        WHERE r.customer_id = %s
    """, (cust_id,))
    rentals = cursor.fetchall()
    cursor.execute("""
        SELECT p.* FROM payments p
        JOIN rentals r ON p.rental_id = r.rental_id
        WHERE r.customer_id = %s
    """, (cust_id,))
    payments = cursor.fetchall()
    cursor.execute("SELECT * FROM customers WHERE customer_id=%s", (cust_id,))
    profile = cursor.fetchone()
    conn.close()
    return render_template('customer_dashboard.html',
                           rentals=rentals,
                           payments=payments,
                           profile=profile)


# =============================
# ADMIN — VEHICLES
# =============================

@app.route('/vehicles')
@admin_required
def vehicles():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM vehicles")
    data = cursor.fetchall()
    conn.close()
    return render_template('vehicles.html', records=data)

@app.route('/vehicles/add', methods=['POST'])
@admin_required
def add_vehicle():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO vehicles (type, brand, model, year, status, daily_rate) VALUES (%s,%s,%s,%s,%s,%s)",
        (request.form['type'], request.form['brand'], request.form['model'],
         request.form['year'], request.form['status'], request.form['daily_rate']))
    conn.commit()
    conn.close()
    return redirect(url_for('vehicles'))


# =============================
# ADMIN — CUSTOMERS
# =============================

@app.route('/customers')
@admin_required
def customers():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM customers")
    data = cursor.fetchall()
    conn.close()
    return render_template('customers.html', records=data)

@app.route('/customers/add', methods=['POST'])
@admin_required
def add_customer():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO customers (name, email, phone, license_no) VALUES (%s,%s,%s,%s)",
        (request.form['name'], request.form['email'],
         request.form['phone'], request.form['license_no']))
    customer_id = cursor.lastrowid
    cursor.execute(
        "INSERT INTO users (email, password, role, customer_id) VALUES (%s,%s,'customer',%s)",
        (request.form['email'], request.form['password'], customer_id))
    conn.commit()
    conn.close()
    return redirect(url_for('customers'))


# =============================
# ADMIN — RENTALS
# =============================

@app.route('/rentals')
@admin_required
def rentals():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT r.*, c.name as customer_name, v.brand, v.model
        FROM rentals r
        JOIN customers c ON r.customer_id = c.customer_id
        JOIN vehicles v ON r.vehicle_id = v.vehicle_id
    """)
    data = cursor.fetchall()
    cursor.execute("SELECT customer_id, name FROM customers")
    customers = cursor.fetchall()
    cursor.execute("SELECT vehicle_id, brand, model FROM vehicles WHERE status='available'")
    vehicles = cursor.fetchall()
    conn.close()
    return render_template('rentals.html', records=data,
                           customers=customers, vehicles=vehicles)

@app.route('/rentals/add', methods=['POST'])
@admin_required
def add_rental():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO rentals (customer_id, vehicle_id, start_date, end_date, total_amount, status) VALUES (%s,%s,%s,%s,%s,'active')",
        (request.form['customer_id'], request.form['vehicle_id'],
         request.form['start_date'], request.form['end_date'],
         request.form['total_amount']))
    cursor.execute(
        "UPDATE vehicles SET status='rented' WHERE vehicle_id=%s",
        (request.form['vehicle_id'],))
    conn.commit()
    conn.close()
    return redirect(url_for('rentals'))


# =============================
# ADMIN — PAYMENTS
# =============================

@app.route('/payments')
@admin_required
def payments():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.*, r.rental_id FROM payments p
        JOIN rentals r ON p.rental_id = r.rental_id
    """)
    data = cursor.fetchall()
    cursor.execute("SELECT rental_id FROM rentals WHERE status='active'")
    rentals = cursor.fetchall()
    conn.close()
    return render_template('payments.html', records=data, rentals=rentals)

@app.route('/payments/add', methods=['POST'])
@admin_required
def add_payment():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO payments (rental_id, amount, payment_date, method) VALUES (%s,%s,%s,%s)",
        (request.form['rental_id'], request.form['amount'],
         request.form['payment_date'], request.form['method']))
    conn.commit()
    conn.close()
    return redirect(url_for('payments'))


# =============================
# ADMIN — MAINTENANCE
# =============================

@app.route('/maintenance')
@admin_required
def maintenance():
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT m.*, v.brand, v.model FROM maintenance m
        JOIN vehicles v ON m.vehicle_id = v.vehicle_id
    """)
    data = cursor.fetchall()
    cursor.execute("SELECT vehicle_id, brand, model FROM vehicles")
    vehicles = cursor.fetchall()
    conn.close()
    return render_template('maintenance.html', records=data, vehicles=vehicles)

# ← THIS IS THE FIX: add_maintenance is now OUTSIDE maintenance() function
@app.route('/maintenance/add', methods=['POST'])
@admin_required
def add_maintenance():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO maintenance (vehicle_id, description, start_date, end_date, cost) VALUES (%s,%s,%s,%s,%s)",
        (request.form['vehicle_id'], request.form['description'],
         request.form['start_date'], request.form['end_date'],
         request.form['cost']))
    cursor.execute(
        "UPDATE vehicles SET status='maintenance' WHERE vehicle_id=%s",
        (request.form['vehicle_id'],))
    conn.commit()
    conn.close()
    return redirect(url_for('maintenance'))


# =============================
# SIGNUP
# =============================

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    error = None
    success = None
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        license_no = request.form['license_no']
        password = request.form['password']

        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM users WHERE email=%s", (email,))
        existing = cursor.fetchone()

        if existing:
            error = "An account with this email already exists."
        else:
            cursor.execute(
                "INSERT INTO customers (name, email, phone, license_no) VALUES (%s,%s,%s,%s)",
                (name, email, phone, license_no))
            customer_id = cursor.lastrowid
            cursor.execute(
                "INSERT INTO users (email, password, role, customer_id) VALUES (%s,%s,'customer',%s)",
                (email, password, customer_id))
            conn.commit()
            success = "Account created! You can now log in."

        conn.close()

    return render_template('signup.html', error=error, success=success)


if __name__ == '__main__':
    app.run(debug=True)
