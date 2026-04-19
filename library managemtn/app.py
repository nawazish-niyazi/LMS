from flask import Flask, render_template, request, jsonify, session, redirect, url_for
from flask_cors import CORS
from database import Database
from datetime import date, timedelta, datetime
import os

app = Flask(__name__)
app.secret_key = "library_secret_key"
CORS(app)

db = Database()

# --- Auth Routes ---
@app.route('/')
def index():
    if 'user' in session:
        return render_template('dashboard.html')
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        user = db.fetch_one("SELECT * FROM users WHERE username = %s AND password = %s", (username, password))
        if user:
            session['user'] = user
            return jsonify({"status": "success", "message": "Login successful"})
        return jsonify({"status": "error", "message": "Invalid credentials"}), 401
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# --- Books CRUD ---
@app.route('/api/books', methods=['GET'])
def get_books():
    search = request.args.get('search', '')
    if search:
        query = "SELECT * FROM books WHERE title LIKE %s OR author LIKE %s OR isbn LIKE %s"
        books = db.fetch_all(query, (f"%{search}%", f"%{search}%", f"%{search}%"))
    else:
        books = db.fetch_all("SELECT * FROM books")
    return jsonify(books)

@app.route('/api/books', methods=['POST'])
def add_book():
    data = request.get_json()
    title = data.get('title')
    author = data.get('author')
    category = data.get('category')
    isbn = data.get('isbn')
    qty = int(data.get('quantity', 0))
    
    query = "INSERT INTO books (title, author, category, isbn, quantity, available) VALUES (%s, %s, %s, %s, %s, %s)"
    if db.execute_query(query, (title, author, category, isbn, qty, qty)):
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 500

@app.route('/api/books/<int:book_id>', methods=['PUT'])
def update_book(book_id):
    data = request.get_json()
    query = "UPDATE books SET title=%s, author=%s, category=%s, isbn=%s, quantity=%s WHERE book_id=%s"
    params = (data['title'], data['author'], data['category'], data['isbn'], data['quantity'], book_id)
    if db.execute_query(query, params):
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 500

@app.route('/api/books/<int:book_id>', methods=['DELETE'])
def delete_book(book_id):
    if db.execute_query("DELETE FROM books WHERE book_id = %s", (book_id,)):
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 500

# --- Members CRUD ---
@app.route('/api/members', methods=['GET'])
def get_members():
    search = request.args.get('search', '')
    if search:
        query = "SELECT * FROM members WHERE name LIKE %s OR phone LIKE %s"
        members = db.fetch_all(query, (f"%{search}%", f"%{search}%"))
    else:
        members = db.fetch_all("SELECT * FROM members")
    return jsonify(members)

@app.route('/api/members', methods=['POST'])
def add_member():
    data = request.get_json()
    query = "INSERT INTO members (name, phone, email, membership_date) VALUES (%s, %s, %s, %s)"
    if db.execute_query(query, (data['name'], data['phone'], data['email'], date.today())):
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 500

# --- Issue / Return ---
@app.route('/api/issue', methods=['POST'])
def issue_book():
    data = request.get_json()
    book_id = data.get('book_id')
    member_id = data.get('member_id')
    days = int(data.get('days', 14))
    
    issue_date = date.today()
    return_date = issue_date + timedelta(days=days)
    
    # Check availability
    book = db.fetch_one("SELECT available FROM books WHERE book_id = %s", (book_id,))
    if not book or book['available'] <= 0:
        return jsonify({"status": "error", "message": "Book not available"}), 400
    
    db.execute_query("INSERT INTO issues (book_id, member_id, issue_date, return_date, status) VALUES (%s, %s, %s, %s, 'issued')",
                    (book_id, member_id, issue_date, return_date))
    db.execute_query("UPDATE books SET available = available - 1 WHERE book_id = %s", (book_id,))
    
    return jsonify({"status": "success"})

@app.route('/api/active-issues', methods=['GET'])
def get_active_issues():
    query = """
        SELECT i.issue_id, b.title, m.name, i.issue_date, i.return_date, b.book_id 
        FROM issues i 
        JOIN books b ON i.book_id = b.book_id 
        JOIN members m ON i.member_id = m.member_id 
        WHERE i.status = 'issued'
    """
    issues = db.fetch_all(query)
    # Calculate fines
    today = date.today()
    for i in issues:
        due_date = i['return_date']
        if isinstance(due_date, str):
            due_date = datetime.strptime(due_date, "%Y-%m-%d").date()
        days_late = max(0, (today - due_date).days)
        i['fine'] = days_late * 10.0
        i['days_late'] = days_late
    return jsonify(issues)

@app.route('/api/return/<int:issue_id>', methods=['POST'])
def return_book(issue_id):
    data = request.get_json()
    fine_amt = float(data.get('fine', 0))
    
    issue = db.fetch_one("SELECT book_id FROM issues WHERE issue_id = %s", (issue_id,))
    if not issue:
        return jsonify({"status": "error"}), 404
    
    db.execute_query("UPDATE issues SET status = 'returned' WHERE issue_id = %s", (issue_id,))
    db.execute_query("UPDATE books SET available = available + 1 WHERE book_id = %s", (issue['book_id'],))
    
    if fine_amt > 0:
        db.execute_query("INSERT INTO fines (issue_id, amount, status) VALUES (%s, %s, 'paid')", (issue_id, fine_amt))
        
    return jsonify({"status": "success"})

# --- Reports ---
@app.route('/api/stats', methods=['GET'])
def get_stats():
    total_books = db.fetch_one("SELECT SUM(quantity) as total FROM books")['total'] or 0
    active_issues = db.fetch_one("SELECT COUNT(*) as count FROM issues WHERE status = 'issued'")['count'] or 0
    total_members = db.fetch_one("SELECT COUNT(*) as count FROM members")['count'] or 0
    total_fines = db.fetch_one("SELECT SUM(amount) as total FROM fines")['total'] or 0
    
    return jsonify({
        "total_books": total_books,
        "active_issues": active_issues,
        "total_members": total_members,
        "total_fines": float(total_fines)
    })

if __name__ == '__main__':
    app.run(debug=True, port=5000)
