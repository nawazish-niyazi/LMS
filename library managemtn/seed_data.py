from database import Database
from datetime import date, timedelta

def seed():
    db = Database()
    print("Starting data seeding for Web LMS...")

    # 1. Seed Books
    books = [
        ("The Great Gatsby", "F. Scott Fitzgerald", "Classic", "9780743273565", 10),
        ("1984", "George Orwell", "Dystopian", "9780451524935", 5),
        ("To Kill a Mockingbird", "Harper Lee", "Fiction", "9780061120084", 8),
        ("A Brief History of Time", "Stephen Hawking", "Science", "9780553109573", 12),
        ("The Hobbit", "J.R.R. Tolkien", "Fantasy", "9780547928227", 15),
        ("Clean Code", "Robert C. Martin", "Programming", "9780132350884", 20),
        ("Python Crash Course", "Eric Matthes", "Programming", "9781593279288", 10)
    ]

    for title, author, cat, isbn, qty in books:
        # Check if already exists (Database now returns dictionary)
        exists = db.fetch_one("SELECT * FROM books WHERE isbn = %s", (isbn,))
        if not exists:
            db.execute_query(
                "INSERT INTO books (title, author, category, isbn, quantity, available) VALUES (%s, %s, %s, %s, %s, %s)",
                (title, author, cat, isbn, qty, qty)
            )
            print(f"Added book: {title}")

    # 2. Seed Members
    members = [
        ("John Doe", "1234567890", "john@example.com"),
        ("Jane Smith", "9876543210", "jane@test.org"),
        ("Alice Cooper", "5550192837", "alice@lms.com")
    ]

    for name, phone, email in members:
        exists = db.fetch_one("SELECT * FROM members WHERE phone = %s", (phone,))
        if not exists:
            db.execute_query(
                "INSERT INTO members (name, phone, email, membership_date) VALUES (%s, %s, %s, %s)",
                (name, phone, email, date.today())
            )
            print(f"Registered member: {name}")

    # 3. Seed demo issue record if empty
    res = db.fetch_one("SELECT COUNT(*) as count FROM issues")
    if res and res['count'] == 0:
        book = db.fetch_one("SELECT book_id FROM books LIMIT 1")
        m = db.fetch_one("SELECT member_id FROM members LIMIT 1")
        if book and m:
            issue_date = date.today() - timedelta(days=5)
            due_date = date.today() + timedelta(days=9)
            db.execute_query(
                "INSERT INTO issues (book_id, member_id, issue_date, return_date, status) VALUES (%s, %s, %s, %s, 'issued')",
                (book['book_id'], m['member_id'], issue_date, due_date)
            )
            db.execute_query("UPDATE books SET available = available - 1 WHERE book_id = %s", (book['book_id'],))
            print("Created a demo issue record.")

    print("\nSeeding complete! Database ready for the web application.")

if __name__ == "__main__":
    seed()

