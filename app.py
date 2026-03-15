from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect('database.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS students
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  name TEXT,
                  email TEXT,
                  course TEXT,
                  marks INTEGER)''')
    conn.close()

# ---------------- DASHBOARD ----------------

@app.route('/')
def dashboard():
    search = request.args.get('search')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if search:
        cursor.execute("SELECT * FROM students WHERE name LIKE ?", ('%' + search + '%',))
    else:
        cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()
    conn.close()

    return render_template('dashboard.html', students=students)

# ---------------- ADD STUDENT ----------------

@app.route('/add', methods=['GET', 'POST'])
def add_student():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        course = request.form['course']
        marks = request.form['marks']

        conn = sqlite3.connect('database.db')
        conn.execute("INSERT INTO students (name,email,course,marks) VALUES (?,?,?,?)",
                     (name, email, course, marks))
        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    return render_template('add.html')

# ---------------- DELETE STUDENT ----------------

@app.route('/delete/<int:id>')
def delete_student(id):
    conn = sqlite3.connect('database.db')
    conn.execute("DELETE FROM students WHERE id=?", (id,))
    conn.commit()
    conn.close()

    return redirect(url_for('dashboard'))

# ---------------- EDIT STUDENT ----------------

@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        course = request.form['course']
        marks = request.form['marks']

        cursor.execute("""UPDATE students 
                          SET name=?, email=?, course=?, marks=? 
                          WHERE id=?""",
                       (name, email, course, marks, id))
        conn.commit()
        conn.close()

        return redirect(url_for('dashboard'))

    cursor.execute("SELECT * FROM students WHERE id=?", (id,))
    student = cursor.fetchone()
    conn.close()

    return render_template('edit.html', student=student)

# ---------------- RUN ----------------

if __name__ == '__main__':
    init_db()
    app.run(debug=True)
