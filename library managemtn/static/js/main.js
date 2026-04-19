// Global Helper for Fetching
async function apiFetch(url, method = 'GET', body = null) {
    const options = {
        method,
        headers: { 'Content-Type': 'application/json' }
    };
    if (body) options.body = JSON.stringify(body);
    const res = await fetch(url, options);
    return res.json();
}

// Initial Dashboard Load
document.addEventListener('DOMContentLoaded', () => {
    if (document.getElementById('nav-dashboard')) {
        loadDashboard();
    }
});

function setActiveNav(id) {
    document.querySelectorAll('.sidebar .nav-links a').forEach(a => a.classList.remove('active'));
    document.getElementById(id).classList.add('active');
}

async function loadDashboard() {
    setActiveNav('nav-dashboard');
    document.getElementById('page-title').innerText = "Dashboard Overview";
    const stats = await apiFetch('/api/stats');
    
    const html = `
        <div class="stats-grid">
            <div class="stat-card primary">
                <div class="title">TOTAL BOOKS</div>
                <div class="value">${stats.total_books}</div>
                <i class="fa-solid fa-book" style="position: absolute; right: 2rem; bottom: 1.5rem; font-size: 2.5rem; opacity: 0.1;"></i>
            </div>
            <div class="stat-card secondary">
                <div class="title">ACTIVE ISSUES</div>
                <div class="value">${stats.active_issues}</div>
                <i class="fa-solid fa-handshake-angle" style="position: absolute; right: 2rem; bottom: 1.5rem; font-size: 2.5rem; opacity: 0.1;"></i>
            </div>
            <div class="stat-card accent">
                <div class="title">TOTAL MEMBERS</div>
                <div class="value">${stats.total_members}</div>
                <i class="fa-solid fa-users" style="position: absolute; right: 2rem; bottom: 1.5rem; font-size: 2.5rem; opacity: 0.1;"></i>
            </div>
            <div class="stat-card success">
                <div class="title">COLLECTED FINES</div>
                <div class="value">$${stats.total_fines.toFixed(2)}</div>
                <i class="fa-solid fa-dollar-sign" style="position: absolute; right: 2rem; bottom: 1.5rem; font-size: 2.5rem; opacity: 0.1;"></i>
            </div>
        </div>
        
        <div class="section-card">
            <div class="section-header">
                <h3>Recent Activity & Quick Search</h3>
                <div style="display: flex; gap: 10px;">
                    <button class="btn btn-primary" onclick="loadBooksPage()"><i class="fa-solid fa-plus"></i> New Book</button>
                    <button class="btn btn-secondary" onclick="loadIssuesPage()"><i class="fa-solid fa-plus"></i> Issue Book</button>
                </div>
            </div>
            <p style="color: var(--text-muted);">Welcome to Core Library Management. Use the sidebar to manage inventory, members, and tracking.</p>
        </div>
    `;
    document.getElementById('dynamic-content').innerHTML = html;
}

// --- Books Management ---
async function loadBooksPage() {
    setActiveNav('nav-books');
    document.getElementById('page-title').innerText = "Books Inventory Management";
    
    const books = await apiFetch('/api/books');
    let tableRows = '';
    books.forEach(b => {
        tableRows += `
            <tr>
                <td>${b.book_id}</td>
                <td style="font-weight: 600;">${b.title}</td>
                <td>${b.author}</td>
                <td>${b.category}</td>
                <td>${b.isbn}</td>
                <td>${b.quantity}</td>
                <td style="color: ${b.available > 0 ? 'var(--success)' : 'var(--danger)'}; font-weight: 800;">${b.available}</td>
                <td>
                    <button class="btn btn-danger btn-sm" style="padding: 5px 10px;" onclick="deleteBook(${b.book_id})"><i class="fa-solid fa-trash"></i></button>
                </td>
            </tr>
        `;
    });

    const html = `
        <div class="section-card">
            <div class="section-header">
                <h3>Complete Library Catalog</h3>
                <button class="btn btn-primary" onclick="showAddBookModal()"><i class="fa-solid fa-plus"></i> Add New Book</button>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Title</th>
                        <th>Author</th>
                        <th>Category</th>
                        <th>ISBN</th>
                        <th>Qty</th>
                        <th>Avail</th>
                        <th>Action</th>
                    </tr>
                </thead>
                <tbody>${tableRows}</tbody>
            </table>
        </div>
    `;
    document.getElementById('dynamic-content').innerHTML = html;
}

function showAddBookModal() {
    Swal.fire({
        title: 'Add New Book',
        html: `
            <input id="swal-title" class="swal2-input" placeholder="Book Title">
            <input id="swal-author" class="swal2-input" placeholder="Author Name">
            <input id="swal-category" class="swal2-input" placeholder="Category">
            <input id="swal-isbn" class="swal2-input" placeholder="ISBN Number">
            <input id="swal-qty" class="swal2-input" type="number" placeholder="Quantity">
        `,
        focusConfirm: false,
        confirmButtonColor: '#1A237E',
        preConfirm: () => {
            return {
                title: document.getElementById('swal-title').value,
                author: document.getElementById('swal-author').value,
                category: document.getElementById('swal-category').value,
                isbn: document.getElementById('swal-isbn').value,
                quantity: document.getElementById('swal-qty').value
            }
        }
    }).then(async (result) => {
        if (result.isConfirmed) {
            await apiFetch('/api/books', 'POST', result.value);
            loadBooksPage();
            Swal.fire('Success', 'Book added successfully!', 'success');
        }
    });
}

async function deleteBook(id) {
    const res = await Swal.fire({
        title: 'Are you sure?',
        text: "You won't be able to revert this!",
        icon: 'warning',
        showCancelButton: true,
        confirmButtonColor: '#D32F2F',
        cancelButtonColor: '#1A237E',
        confirmButtonText: 'Yes, delete it!'
    });
    
    if (res.isConfirmed) {
        await apiFetch(`/api/books/${id}`, 'DELETE');
        loadBooksPage();
        Swal.fire('Deleted!', 'Book record has been removed.', 'success');
    }
}

// --- Members Management ---
async function loadMembersPage() {
    setActiveNav('nav-members');
    document.getElementById('page-title').innerText = "Members Directory";
    
    const members = await apiFetch('/api/members');
    let tableRows = '';
    members.forEach(m => {
        tableRows += `
            <tr>
                <td>${m.member_id}</td>
                <td style="font-weight: 600;">${m.name}</td>
                <td>${m.phone}</td>
                <td>${m.email}</td>
                <td>${m.membership_date}</td>
            </tr>
        `;
    });

    const html = `
        <div class="section-card">
            <div class="section-header">
                <h3>Registered Members</h3>
                <button class="btn btn-primary" onclick="showAddMemberModal()"><i class="fa-solid fa-plus"></i> New Member</button>
            </div>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Name</th>
                        <th>Phone</th>
                        <th>Email</th>
                        <th>Join Date</th>
                    </tr>
                </thead>
                <tbody>${tableRows}</tbody>
            </table>
        </div>
    `;
    document.getElementById('dynamic-content').innerHTML = html;
}

function showAddMemberModal() {
    Swal.fire({
        title: 'Register New Member',
        html: `
            <input id="swal-name" class="swal2-input" placeholder="Full Name">
            <input id="swal-phone" class="swal2-input" placeholder="Phone Number">
            <input id="swal-email" class="swal2-input" placeholder="Email Address">
        `,
        confirmButtonColor: '#1A237E',
        preConfirm: () => {
            return {
                name: document.getElementById('swal-name').value,
                phone: document.getElementById('swal-phone').value,
                email: document.getElementById('swal-email').value
            }
        }
    }).then(async (result) => {
        if (result.isConfirmed) {
            await apiFetch('/api/members', 'POST', result.value);
            loadMembersPage();
            Swal.fire('Success', 'Member registered!', 'success');
        }
    });
}

// --- Issue / Return Management ---
async function loadIssuesPage() {
    setActiveNav('nav-issues');
    document.getElementById('page-title').innerText = "Issue & Return Tracking";
    
    const issues = await apiFetch('/api/active-issues');
    let tableRows = '';
    issues.forEach(i => {
        tableRows += `
            <tr>
                <td>${i.issue_id}</td>
                <td>${i.title}</td>
                <td>${i.name}</td>
                <td>${i.issue_date}</td>
                <td>${i.return_date}</td>
                <td style="color: ${i.fine > 0 ? 'var(--danger)' : 'var(--text-muted)'}; font-weight: 700;">$${i.fine.toFixed(2)}</td>
                <td>
                    <button class="btn btn-secondary btn-sm" style="padding: 5px 10px;" onclick="returnBook(${i.issue_id}, ${i.fine})"><i class="fa-solid fa-rotate-left"></i> Return</button>
                </td>
            </tr>
        `;
    });

    const html = `
        <div style="display: grid; grid-template-columns: 1fr 2fr; gap: 1.5rem;">
            <div class="section-card">
                <h3>Issue Book</h3>
                <p style="margin-bottom: 20px; font-size: 0.9rem; color: var(--text-muted);">Assign books to members for a specific duration.</p>
                <form id="issue-form" onsubmit="handleIssue(event)">
                    <label>Select Book ID</label>
                    <input type="number" id="issue-book-id" placeholder="Book ID Number" required>
                    <label>Select Member ID</label>
                    <input type="number" id="issue-member-id" placeholder="Member ID Number" required>
                    <label>Duration (Days)</label>
                    <input type="number" id="issue-days" value="14" required>
                    <button type="submit" class="btn btn-primary" style="width: 100%; justify-content: center;">Confirm Issuance</button>
                </form>
            </div>
            
            <div class="section-card">
                <h3>Currently Issued</h3>
                <p style="margin-bottom: 20px; font-size: 0.9rem; color: var(--text-muted);">Active books currently out on loan.</p>
                <table>
                    <thead>
                        <tr>
                            <th>IssueID</th>
                            <th>Book</th>
                            <th>Member</th>
                            <th>Issue Date</th>
                            <th>Due Date</th>
                            <th>Fine</th>
                            <th>Action</th>
                        </tr>
                    </thead>
                    <tbody>${tableRows}</tbody>
                </table>
            </div>
        </div>
    `;
    document.getElementById('dynamic-content').innerHTML = html;
}

async function handleIssue(e) {
    e.preventDefault();
    const data = {
        book_id: document.getElementById('issue-book-id').value,
        member_id: document.getElementById('issue-member-id').value,
        days: document.getElementById('issue-days').value
    };
    
    const res = await apiFetch('/api/issue', 'POST', data);
    if (res.status === 'success') {
        loadIssuesPage();
        Swal.fire('Success', 'Book issued successfully!', 'success');
    } else {
        Swal.fire('Error', res.message || 'Operation failed', 'error');
    }
}

async function returnBook(id, fine) {
    const confirm = await Swal.fire({
        title: 'Complete Return?',
        text: fine > 0 ? `Member owes $${fine.toFixed(2)} in fines. Mark as paid and return?` : "Confirm book return.",
        icon: 'info',
        showCancelButton: true,
        confirmButtonColor: '#4CAF50',
        cancelButtonText: 'Cancel'
    });
    
    if (confirm.isConfirmed) {
        await apiFetch(`/api/return/${id}`, 'POST', { fine });
        loadIssuesPage();
        Swal.fire('Returned', 'Database updated and inventory restored.', 'success');
    }
}

// --- Reports Management ---
async function loadReportsPage() {
    setActiveNav('nav-reports');
    document.getElementById('page-title').innerText = "System Audit Reports";
    
    const stats = await apiFetch('/api/stats');
    
    const html = `
        <div class="section-card">
            <div class="section-header">
                <h3>Library Performance Analytics</h3>
                <span>Export as CSV <i class="fa-solid fa-file-export"></i></span>
            </div>
            <div style="display: flex; gap: 3rem; margin-bottom: 3rem;">
                <div>
                    <h5 style="color: var(--text-muted);">BOOK REVENUE (FINES)</h5>
                    <p style="font-size: 2.5rem; font-weight: 800; color: var(--success);">$${stats.total_fines.toFixed(2)}</p>
                </div>
                <div>
                    <h5 style="color: var(--text-muted);">TOTAL INVENTORY STRENGTH</h5>
                    <p style="font-size: 2.5rem; font-weight: 800; color: var(--primary);">${stats.total_books}</p>
                </div>
            </div>
            
            <div style="padding: 2rem; background: var(--bg); border-radius: 15px; text-align: center;">
                <i class="fa-solid fa-chart-line" style="font-size: 4rem; color: var(--primary-light); opacity: 0.2; margin-bottom: 1rem;"></i>
                <p>Advanced data visualization and export features can be integrated via Chart.js.</p>
                <button class="btn btn-primary" onclick="window.print()" style="margin-top: 1rem;">Print Full Status Report</button>
            </div>
        </div>
    `;
    document.getElementById('dynamic-content').innerHTML = html;
}
