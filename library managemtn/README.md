# 📚 Library Management System (Web Edition)

Ek professional aur premium look wala Library Management System jo **Python (Flask)** aur **SQLite** par bana hai. Isme aap books manage kar sakte hain, members register kar sakte hain, aur book issue/return ka poora track rakh sakte hain woh bhi automatic fine calculation ke saath.

---

## 🌟 Key Features
*   **Premium Web UI**: Modern aur clean design jo browser par chalta hai.
*   **One-Click Setup**: Kisi bhi dependency ko manually install karne ki zaroorat nahi.
*   **Portable Database**: SQLite use kiya gaya hai, isliye **MySQL ya XAMPP ki zaroorat nahi hai**.
*   **Smart Automation**: Setup script khud check karti hai ki Python hai ya nahi, aur sari requirements khud install karti hai.
*   **Real-time Stats**: Dashboard par total books, active issues, aur total fines ka live data dikhta hai.

---

## 🛠️ Kaise Chalayein? (Setup Instructions)

Is project ko chalana bahut hi aasaan hai, bas neeche diye gaye steps follow karein:

1.  **Folder Extract Karein**: Sabse pehle ZIP file ko extract karein.
2.  **Double Click Karein**: Folder ke andar **`setup_and_run.bat`** naam ki file hogi, uspar double-click kar dein.
3.  **Magic Dekhein**: 
    *   Script khud check karegi ki aapke computer mein Python hai ya nahi (Nahi hoga toh install karne ki koshish karegi).
    *   Saari libraries (Flask, etc.) install ho jayengi.
    *   Database apne aap ban jayega.
    *   Browser mein Library System apne aap khul jayega!

**Login Details:**
*   **Username**: `admin`
*   **Password**: `admin123`

---

## 🏗️ System Architecture

### 📊 Entity Relationship Diagram (ERD)
Database ka structure aur tables ke beech ka rishta (Relationships) neeche diya gaya hai:

```mermaid
erDiagram
    BOOKS ||--o{ ISSUES : "contains"
    MEMBERS ||--o{ ISSUES : "is issued to"
    ISSUES ||--o| FINES : "generates"
    
    BOOKS {
        int book_id PK
        string title
        string author
        string category
        string isbn UK
        int quantity
        int available
    }
    
    MEMBERS {
        int member_id PK
        string name
        string phone UK
        string email
        date membership_date
    }
    
    USERS {
        int user_id PK
        string username UK
        string password
        string role
    }
    
    ISSUES {
        int issue_id PK
        int book_id FK
        int member_id FK
        date issue_date
        date return_date
        string status
    }
    
    FINES {
        int fine_id PK
        int issue_id FK
        real amount
        string status
    }
```

---

### 🔄 Data Flow Diagram (DFD - Level 1)
Data system mein kaise flow karta hai, uska flowchart yahan hai:

```mermaid
graph TD
    User((Librarian/Admin)) -->|Login Credentials| P1[Authentication System]
    P1 -->|Access Granted| User
    
    User -->|Book Info| P2[Book Inventory Management]
    P2 <-->|Store/Retrieve| DB[(SQLite Database)]
    
    User -->|Member Info| P3[Member Directory]
    P3 <-->|Store/Retrieve| DB
    
    User -->|Issue Req| P4[Book Issue Engine]
    P4 -->|Stock Check| DB
    DB -->|Update Count| P4
    
    User -->|Return Req| P5[Return & Fine System]
    P5 -->|Calculate Overdue| DB
    P5 -->|Update Issue Status| DB
    
    DB -->|Fetch Stats| P6[Dashboard/Reports]
    P6 -->|Visual Analytics| User
```

---

## 📁 Folder Structure
*   `app.py`: Main Flask application file.
*   `database.py`: Database connection aur tables banane ki logic.
*   `seed_data.py`: Initial data (Admin login, dummy books) bharne ke liye script.
*   `templates/`: Saare HTML files (UI design).
*   `static/`: CSS aur Javascript files aesthetics ke liye.
*   `setup_and_run.bat`: One-click master script.

---
*Developed with ❤️ for a Seamless Library Experience.*
