from flask import Flask, render_template, request, redirect, url_for, session
import sqlite3
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "ansh123"

def get_db():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row
    return conn

# Database Tables Banao
def init_db():
    conn = get_db()
    conn.execute('''CREATE TABLE IF NOT EXISTS users
        (id INTEGER PRIMARY KEY, username TEXT UNIQUE, password TEXT)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS students
        (id INTEGER PRIMARY KEY, name TEXT, email TEXT, course TEXT)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def home():
    return redirect('/login')

@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        u = request.form['username']
        p = generate_password_hash(request.form['password'])
        try:
            conn = get_db()
            conn.execute("INSERT INTO users (username,password) VALUES (?,?)",(u,p))
            conn.commit(); conn.close()
            return redirect('/login')
        except:
            return "Username already hai!"
    return render_template('register.html')

@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = request.form['username']
        p = request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username=?",(u,)).fetchone()
        conn.close()
        if user and check_password_hash(user['password'], p):
            session['user'] = u
            return redirect('/dashboard')
        return "Galat username / password!"
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')

@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    students = conn.execute("SELECT * FROM students").fetchall()
    conn.close()
    return render_template('dashboard.html', students=students)

@app.route('/add', methods=['GET','POST'])
def add():
    if 'user' not in session:
        return redirect('/login')
    if request.method == 'POST':
        conn = get_db()
        conn.execute("INSERT INTO students (name,email,course) VALUES (?,?,?)",
            (request.form['name'], request.form['email'], request.form['course']))
        conn.commit(); conn.close()
        return redirect('/dashboard')
    return render_template('add.html')

@app.route('/edit/<int:id>', methods=['GET','POST'])
def edit(id):
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    if request.method == 'POST':
        conn.execute("UPDATE students SET name=?,email=?,course=? WHERE id=?",
            (request.form['name'], request.form['email'], request.form['course'], id))
        conn.commit(); conn.close()
        return redirect('/dashboard')
    s = conn.execute("SELECT * FROM students WHERE id=?",(id,)).fetchone()
    conn.close()
    return render_template('edit.html', student=s)

@app.route('/delete/<int:id>')
def delete(id):
    if 'user' not in session:
        return redirect('/login')
    conn = get_db()
    conn.execute("DELETE FROM students WHERE id=?",(id,))
    conn.commit(); conn.close()
    return redirect('/dashboard')

if __name__ == '__main__':
    app.run(debug=True)




if __name__ == '__main__':
    app.run(debug=True)