import sqlite3
import re
from flask import Flask, request, render_template, redirect, url_for, flash

app = Flask(__name__)
# Цей ключ необхідний для шифрування сесій. Замініть його на випадковий і складний.
app.secret_key = 'your_super_secret_key_here' 

# Ініціалізація БД
def init_db():
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE
            )
        ''')
        conn.commit()
    except sqlite3.Error as e:
        print(f"Помилка підключення до бази даних: {e}")
    finally:
        if conn:
            conn.close()

# Валідація
def validate_data(name, email):
    if not name or not email:
        return "Будь ласка, заповніть усі поля форми."
    if not re.fullmatch(r'^[a-zA-Zа-яА-Я\s]{2,50}$', name):
        return "Ім'я може містити лише літери та пробіли, і мати довжину від 2 до 50 символів."
    if not re.fullmatch(r'[^@]+@[^@]+\.[^@]+', email):
        return "Некоректний формат електронної пошти."
    return None

# Збереження у БД
def save_to_db(name, email):
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, email) VALUES (?, ?)", (name, email))
        conn.commit()
        return None
    except sqlite3.IntegrityError:
        return "Користувач з такою електронною поштою вже існує."
    except sqlite3.Error as e:
        return f"Помилка бази даних: {e}"
    finally:
        if conn:
            conn.close()

# Отримати всі дані
def get_all_users():
    try:
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute("SELECT name, email FROM users")
        rows = cursor.fetchall()
        return rows
    except sqlite3.Error as e:
        print(f"Помилка при читанні: {e}")
        return []
    finally:
        if conn:
            conn.close()

@app.route('/')
def index():
    init_db()
    users = get_all_users()
    # Flash-повідомлення автоматично передаються в шаблон
    return render_template('index.html', users=users)

@app.route('/submit', methods=['POST'])
def submit():
    name = request.form.get('name')
    email = request.form.get('email')

    # Валідація даних
    error = validate_data(name, email)
    if error:
        flash(f"Помилка: {error}", 'error')
        return redirect(url_for('index'))

    # Збереження в БД
    db_error = save_to_db(name, email)
    if db_error:
        flash(f"Помилка БД: {db_error}", 'error')
        return redirect(url_for('index'))

    flash(f"Дані успішно збережено! Ім'я: {name}, Email: {email}.", 'success')
    return redirect(url_for('index'))

@app.route('/submit', methods=['GET'])
def handle_get():
    # Обробка GET-запиту, яка просто перенаправляє на головну
    flash("Дані через метод GET не обробляються.", 'info')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)