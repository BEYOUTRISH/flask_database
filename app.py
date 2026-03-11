from flask import Flask, render_template, request, redirect, session
import pymysql

app = Flask(__name__)
app.secret_key = "secret123"

# ---------------- DATABASE CONNECTION ----------------
def get_db_connection():
    return pymysql.connect(
        host="localhost",
        user="root",
        password="Trish@900",
        database="flask_auth",
        cursorclass=pymysql.cursors.DictCursor
    )


# ---------------- STUDENT LOGIN ----------------
@app.route('/', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=%s AND role='student'", (email,))
        user = cursor.fetchone()

        if user and user['password'] == password:

            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = 'student'

            return redirect('/dashboard')

        return "Invalid student login"

    return render_template("login.html")


# ---------------- ADMIN LOGIN ----------------
@app.route('/admin-login', methods=['GET','POST'])
def admin_login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("SELECT * FROM users WHERE email=%s AND role='admin'", (email,))
        admin = cursor.fetchone()

        if admin and admin['password'] == password:

            session['user_id'] = admin['id']
            session['username'] = admin['username']
            session['role'] = 'admin'

            return redirect('/admin')

        return "Invalid admin login"

    return render_template("admin_login.html")


# ---------------- SIGNUP ----------------
@app.route('/signup', methods=['GET','POST'])
def signup():

    if request.method == 'POST':

        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO users (username,email,password,role) VALUES (%s,%s,%s,'student')",
            (username,email,password)
        )

        conn.commit()

        return redirect('/')

    return render_template("signup.html")


# ---------------- STUDENT DASHBOARD ----------------
@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/')

    if session['role'] == 'admin':
        return redirect('/admin')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE id=%s",(session['user_id'],))
    user = cursor.fetchone()

    grade_map = {"O":10,"E":9,"A":8,"B":7}

    subjects = [
        user['ML'], user['AI'], user['NLP'],
        user['UHV'], user['AD_LAB'],
        user['AI_LAB'], user['HMC']
    ]

    total = 0
    count = 0

    for g in subjects:
        if g in grade_map:
            total += grade_map[g]
            count += 1

    sgpa = round(total/count,2) if count > 0 else "Not Calculated"

    return render_template("dashboard.html", user=user, sgpa=sgpa)


# ---------------- ADMIN PANEL ----------------
@app.route('/admin')
def admin():

    if 'user_id' not in session or session['role'] != 'admin':
        return redirect('/admin-login')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE role='student'")
    users = cursor.fetchall()

    return render_template("admin.html", users=users)


# ---------------- UPDATE GRADES ----------------
@app.route('/update_grade/<int:id>', methods=['POST'])
def update_grade(id):

    if session['role'] != 'admin':
        return redirect('/admin-login')

    ML = request.form['ML']
    AI = request.form['AI']
    NLP = request.form['NLP']
    UHV = request.form['UHV']
    AD_LAB = request.form['AD_LAB']
    AI_LAB = request.form['AI_LAB']
    HMC = request.form['HMC']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("""
        UPDATE users SET
        ML=%s, AI=%s, NLP=%s, UHV=%s,
        AD_LAB=%s, AI_LAB=%s, HMC=%s
        WHERE id=%s
    """,(ML,AI,NLP,UHV,AD_LAB,AI_LAB,HMC,id))

    conn.commit()

    return redirect('/admin')


# ---------------- DELETE STUDENT ----------------
@app.route('/delete_student/<int:id>')
def delete_student(id):

    if session['role'] != 'admin':
        return redirect('/admin-login')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM users WHERE id=%s",(id,))
    conn.commit()

    return redirect('/admin')


# ---------------- PROFILE ----------------
@app.route('/profile')
def profile():

    if 'user_id' not in session:
        return redirect('/')

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE id=%s",(session['user_id'],))
    user = cursor.fetchone()

    return render_template("profile.html", user=user)


# ---------------- UPDATE PROFILE ----------------
@app.route('/update_profile', methods=['POST'])
def update_profile():

    username = request.form['username']
    email = request.form['email']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE users SET username=%s,email=%s WHERE id=%s",
        (username,email,session['user_id'])
    )

    conn.commit()

    return redirect('/profile')


# ---------------- CHANGE PASSWORD ----------------
@app.route('/change_password', methods=['POST'])
def change_password():

    old_password = request.form['old_password']
    new_password = request.form['new_password']

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT password FROM users WHERE id=%s",(session['user_id'],))
    user = cursor.fetchone()

    if user['password'] != old_password:
        return "Old password incorrect"

    cursor.execute(
        "UPDATE users SET password=%s WHERE id=%s",
        (new_password,session['user_id'])
    )

    conn.commit()

    return redirect('/profile')


# ---------------- LOGOUT ----------------
@app.route('/logout')
def logout():

    session.clear()
    return redirect('/')


if __name__ == "__main__":
    app.run(debug=True)