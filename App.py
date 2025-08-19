import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import sqlite3
import pandas as pd   # 🔹 for exporting to Excel

# ---------------- Database setup ----------------
conn = sqlite3.connect('app_data.db')
cursor = conn.cursor()

cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id TEXT PRIMARY KEY,
        password TEXT
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS customer_details (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id TEXT,
        date TEXT,
        name TEXT,
        reference_no TEXT,
        mobile_no TEXT,
        adher_number TEXT,     -- 🔹 Added Adher Number column
        amount REAL,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
''')

cursor.execute('''
    CREATE TABLE IF NOT EXISTS last_user (
        user_id TEXT
    )
''')

cursor.execute("INSERT OR IGNORE INTO users VALUES (?, ?)", ('1A796518', '511'))
conn.commit()

# ---------------- Login function ----------------
def login():
    entered_id = id_entry.get().strip()
    entered_password = password_entry.get().strip()
    cursor.execute("SELECT * FROM users WHERE id=? AND password=?", (entered_id, entered_password))
    user = cursor.fetchone()
    if user:
        cursor.execute("DELETE FROM last_user")
        cursor.execute("INSERT INTO last_user VALUES (?)", (entered_id,))
        conn.commit()
        messagebox.showinfo("✅ Login Successful", f"Welcome {entered_id}!")
        login_window.destroy()
        show_details_page(entered_id)
    else:
        messagebox.showerror("❌ Login Failed", "Invalid ID or Password")

# ---------------- Customer details window ----------------
def show_details_page(user_id):
    details_window = tk.Tk()
    details_window.title("Customer Details")
    details_window.configure(bg="#1e3d59")
    details_window.geometry('800x600')
    details_window.resizable(False, False)
    details_window.iconbitmap("customer-service.ico")

    title = tk.Label(details_window, text="Customer Details", font=('Helvetica', 26, 'bold'),
                     fg="white", bg="#1e3d59", pady=15)
    title.pack()

    form_frame = tk.Frame(details_window, bg="#1e3d59")
    form_frame.pack(pady=20)

    def add_field(label, row):
        tk.Label(form_frame, text=label, font=('Helvetica', 16, 'bold'),
                 fg="white", bg="#1e3d59", anchor="w").grid(row=row, column=0, padx=10, pady=8, sticky="w")
        entry = tk.Entry(form_frame, font=('Helvetica', 13), width=30, bd=2, relief="solid")
        entry.grid(row=row, column=1, padx=10, pady=8, ipady=3)
        return entry

    date_entry = add_field("📅 Date:", 0)
    name_entry = add_field("👤 Name:", 1)
    ref_no_entry = add_field("🔖 Reference No:", 2)
    mobile_entry = add_field("📱 Mobile No:", 3)
    adher_entry = add_field("🆔 Aadhar Number:", 4)   # 🔹 New Entry
    amount_entry = add_field("🪧 Status:", 5)

    def reset_fields():
        for entry in [date_entry, name_entry, ref_no_entry, mobile_entry, adher_entry, amount_entry]:
            entry.delete(0, tk.END)
        date_entry.focus()

    def save_details():
        cursor.execute(
            "INSERT INTO customer_details (user_id, date, name, reference_no, mobile_no, adher_number, amount) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, date_entry.get(), name_entry.get(), ref_no_entry.get(),
             mobile_entry.get(), adher_entry.get(), amount_entry.get())
        )
        conn.commit()
        messagebox.showinfo("✅ Success", "Customer details saved successfully!")
        reset_fields()

    def fill_form(record):
        reset_fields()
        date_entry.insert(0, record[2])
        name_entry.insert(0, record[3])
        ref_no_entry.insert(0, record[4])
        mobile_entry.insert(0, record[5])
        adher_entry.insert(0, record[6])   # 🔹 Adher filled
        amount_entry.insert(0, record[7])

    def search_and_fill():
        search_values = {
            "date": date_entry.get().strip(),
            "name": name_entry.get().strip(),
            "reference_no": ref_no_entry.get().strip(),
            "mobile_no": mobile_entry.get().strip(),
            "adher_number": adher_entry.get().strip(),   # 🔹 Added in search
            "amount": amount_entry.get().strip(),
            "general": search_entry.get().strip()
        }
        conditions = []
        params = [user_id]
        for field, value in search_values.items():
            if value:
                if field == "general":
                    conditions.append("(date LIKE ? OR name LIKE ? OR reference_no LIKE ? OR mobile_no LIKE ? OR adher_number LIKE ? OR amount LIKE ?)")
                    params.extend([f"%{value}%"] * 6)
                else:
                    conditions.append(f"{field} LIKE ?")
                    params.append(f"%{value}%")
        if not conditions:
            messagebox.showwarning("⚠ Empty Search", "Please enter at least one field to search.")
            return
        query = f"SELECT * FROM customer_details WHERE user_id=? AND {' AND '.join(conditions)}"
        cursor.execute(query, tuple(params))
        results = cursor.fetchall()
        if not results:
            messagebox.showwarning("⚠ No Result", "No matching record found.")
            return
        if len(results) == 1:
            fill_form(results[0])
            messagebox.showinfo("🔍 Search Result", "1 record found and filled.")
        else:
            select_window = tk.Toplevel(details_window)
            select_window.title("Select Record")
            select_window.geometry("600x300")
            select_window.configure(bg="#1e3d59")
            tk.Label(select_window, text="Multiple Records Found:", font=('Helvetica', 14, 'bold'),
                     fg="white", bg="#1e3d59").pack(pady=10)
            tree = ttk.Treeview(select_window, columns=("Date", "Name", "Ref", "Mobile", "Adher", "Amount"), show="headings", height=8)
            tree.heading("Date", text="Date")
            tree.heading("Name", text="Name")
            tree.heading("Ref", text="Ref No")
            tree.heading("Mobile", text="Mobile")
            tree.heading("Adher", text="Adher No")   # 🔹 Added in list
            tree.heading("Amount", text="Amount")
            tree.pack(fill="both", expand=True, pady=10)
            for r in results:
                tree.insert("", "end", values=(r[2], r[3], r[4], r[5], r[6], r[7]))
            def on_select():
                selected = tree.selection()
                if selected:
                    index = tree.index(selected[0])
                    fill_form(results[index])
                    messagebox.showinfo("✅ Record Selected", "Form updated with chosen record.")
                    select_window.destroy()
            tk.Button(select_window, text="Select", command=on_select,
                      font=('Helvetica', 12, 'bold'), bg="green", fg="white").pack(pady=10)
        search_entry.delete(0, tk.END)

    def delete_details():
        if messagebox.askyesno("⚠ Confirm Delete", "Are you sure you want to delete this record?"):
            cursor.execute("DELETE FROM customer_details WHERE user_id=? AND date=? AND name=? AND reference_no=? AND mobile_no=? AND adher_number=? AND amount=?",
                           (user_id, date_entry.get(), name_entry.get(), ref_no_entry.get(), mobile_entry.get(), adher_entry.get(), amount_entry.get()))
            conn.commit()
            messagebox.showinfo("🗑 Deleted", "Record deleted successfully!")
            reset_fields()

    # 🔹 Export all data to Excel
    def export_to_excel():
        cursor.execute("SELECT * FROM customer_details")
        rows = cursor.fetchall()
        if not rows:
            messagebox.showwarning("⚠ No Data", "No customer records found to export.")
            return
        df = pd.DataFrame(rows, columns=["ID", "User ID", "Date", "Name", "Reference No", "Mobile No", "Adher Number", "Amount"])
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                                 filetypes=[("Excel Files", "*.xlsx")],
                                                 title="Save Excel File")
        if file_path:
            df.to_excel(file_path, index=False)
            messagebox.showinfo("✅ Exported", f"Data successfully exported to:\n{file_path}")

    btn_frame = tk.Frame(details_window, bg="#1e3d59")
    btn_frame.pack(pady=20)
    tk.Button(btn_frame, text="💾 Save", command=save_details,
              font=('Helvetica', 14, 'bold'), bg="green", fg="white", width=12).grid(row=0, column=0, padx=10)
    tk.Button(btn_frame, text="🗑 Delete", command=delete_details,
              font=('Helvetica', 14, 'bold'), bg="red", fg="white", width=12).grid(row=0, column=1, padx=10)
    tk.Button(btn_frame, text="🧹 Clear", command=reset_fields,
              font=('Helvetica', 14, 'bold'), bg="blue", fg="white", width=12).grid(row=0, column=2, padx=10)

    search_entry = tk.Entry(details_window, font=('Helvetica', 13), width=30, bd=2, relief="solid")
    search_entry.pack(pady=10)

    button_bar = tk.Frame(details_window, bg="#1e3d59")
    button_bar.pack(pady=5)
    tk.Button(button_bar, text="🔍 Search", command=search_and_fill,
              font=('Helvetica', 14, 'bold'), bg="orange", fg="white", width=12).grid(row=0, column=0, padx=10)
    tk.Button(button_bar, text="📤 Export to Excel", command=export_to_excel,
              font=('Helvetica', 14, 'bold'), bg="purple", fg="white", width=18).grid(row=0, column=1, padx=10)

    details_window.bind('<Return>', lambda event: save_details())
    date_entry.focus()
    details_window.mainloop()

# ---------------- Change User ID Window ----------------
def open_change_userid():
    userid_window = tk.Toplevel(login_window)
    userid_window.title("🆔 Change User ID")
    userid_window.geometry("400x300")
    userid_window.configure(bg="#1e3d59")
    userid_window.resizable(False, False)
    userid_window.iconbitmap("customer-service.ico")   # 🔹 Set icon

    tk.Label(userid_window, text="Current User ID:", font=('Helvetica', 14, 'bold'),
             fg="white", bg="#1e3d59").pack(pady=8)
    old_id_entry = tk.Entry(userid_window, font=('Helvetica', 13), width=25, bd=2, relief="solid")
    old_id_entry.pack(pady=5)

    tk.Label(userid_window, text="Current Password:", font=('Helvetica', 14, 'bold'),
             fg="white", bg="#1e3d59").pack(pady=8)
    password_entry_cu = tk.Entry(userid_window, show="*", font=('Helvetica', 13), width=25, bd=2, relief="solid")
    password_entry_cu.pack(pady=5)

    tk.Label(userid_window, text="New User ID:", font=('Helvetica', 14, 'bold'),
             fg="white", bg="#1e3d59").pack(pady=8)
    new_id_entry = tk.Entry(userid_window, font=('Helvetica', 13), width=25, bd=2, relief="solid")
    new_id_entry.pack(pady=5)

    def change_userid():
        old_id = old_id_entry.get().strip()
        password = password_entry_cu.get().strip()
        new_id = new_id_entry.get().strip()

        if not old_id or not new_id or not password:
            messagebox.showwarning("⚠ Empty Fields", "All fields are required!")
            return

        cursor.execute("SELECT * FROM users WHERE id=? AND password=?", (old_id, password))
        user = cursor.fetchone()
        if not user:
            messagebox.showerror("❌ Error", "Incorrect User ID or Password!")
            return

        try:
            cursor.execute("INSERT INTO users (id, password) VALUES (?, ?)", (new_id, user[1]))
            cursor.execute("UPDATE customer_details SET user_id=? WHERE user_id=?", (new_id, old_id))
            cursor.execute("DELETE FROM users WHERE id=?", (old_id,))
            cursor.execute("DELETE FROM last_user")
            cursor.execute("INSERT INTO last_user VALUES (?)", (new_id,))
            conn.commit()

            id_entry.delete(0, tk.END)
            id_entry.insert(0, new_id)
            messagebox.showinfo("✅ Success", f"User ID changed and old ID deleted!\nOld ID: {old_id}\nNew ID: {new_id}")
            userid_window.destroy()
        except sqlite3.IntegrityError:
            messagebox.showerror("❌ Error", "That User ID already exists!")

    tk.Button(userid_window, text="Change User ID", command=change_userid,
              font=('Helvetica', 13, 'bold'), bg="green", fg="white").pack(pady=15)
    userid_window.bind('<Return>', lambda event: change_userid())

# ---------------- Change Password Window ----------------
def open_change_password():
    password_window = tk.Toplevel(login_window)
    password_window.title("🔑 Change Password")
    password_window.geometry("400x300")
    password_window.configure(bg="#1e3d59")
    password_window.resizable(False, False)
    password_window.iconbitmap("customer-service.ico")   # 🔹 Set icon

    tk.Label(password_window, text="User ID:", font=('Helvetica', 14, 'bold'),
             fg="white", bg="#1e3d59").pack(pady=8)
    user_entry = tk.Entry(password_window, font=('Helvetica', 13), width=25, bd=2, relief="solid")
    user_entry.pack(pady=5)

    tk.Label(password_window, text="Current Password:", font=('Helvetica', 14, 'bold'),
             fg="white", bg="#1e3d59").pack(pady=8)
    current_password_entry = tk.Entry(password_window, show="*", font=('Helvetica', 13), width=25, bd=2, relief="solid")
    current_password_entry.pack(pady=5)

    tk.Label(password_window, text="New Password:", font=('Helvetica', 14, 'bold'),
             fg="white", bg="#1e3d59").pack(pady=8)
    new_password_entry = tk.Entry(password_window, show="*", font=('Helvetica', 13), width=25, bd=2, relief="solid")
    new_password_entry.pack(pady=5)

    def change_password():
        user_id = user_entry.get().strip()
        current_password = current_password_entry.get().strip()
        new_password = new_password_entry.get().strip()

        if not user_id or not current_password or not new_password:
            messagebox.showwarning("⚠ Empty Fields", "All fields are required!")
            return

        cursor.execute("SELECT * FROM users WHERE id=? AND password=?", (user_id, current_password))
        user = cursor.fetchone()
        if not user:
            messagebox.showerror("❌ Error", "Incorrect User ID or Current Password!")
            return

        cursor.execute("UPDATE users SET password=? WHERE id=?", (new_password, user_id))
        conn.commit()
        messagebox.showinfo("✅ Success", f"Password changed successfully for {user_id}!")
        password_window.destroy()

    tk.Button(password_window, text="💾 Save", command=change_password,
              font=('Helvetica', 13, 'bold'), bg="green", fg="white").pack(pady=15)
    password_window.bind('<Return>', lambda event: change_password())

# ---------------- Login Window ----------------
login_window = tk.Tk()
login_window.title("🔐 Login Page")
login_window.configure(bg="#1e3d59")
login_window.geometry('700x300')
login_window.resizable(False, False)
login_window.iconbitmap("customer-service.ico")   # 🔹 Set icon

tk.Label(login_window, text="Welcome To Account Details", font=('Helvetica', 22, 'bold'),
         fg="white", bg="#1e3d59", pady=15).pack()

form_frame = tk.Frame(login_window, bg="#1e3d59")
form_frame.pack(pady=20)

tk.Label(form_frame, text="User ID:", font=('Helvetica', 16, 'bold'), fg="white", bg="#1e3d59").grid(row=0, column=0, pady=10, padx=10)
id_entry = tk.Entry(form_frame, font=('Helvetica', 13), width=25, bd=2, relief="solid")
id_entry.grid(row=0, column=1, pady=10, padx=10)

tk.Label(form_frame, text="Password:", font=('Helvetica', 16, 'bold'), fg="white", bg="#1e3d59").grid(row=1, column=0, pady=10, padx=10)
password_entry = tk.Entry(form_frame, show="*", font=('Helvetica', 13), width=25, bd=2, relief="solid")
password_entry.grid(row=1, column=1, pady=10, padx=10)

# ---------------- Auto-fill last user ID ----------------
cursor.execute("SELECT user_id FROM last_user LIMIT 1")
last_user = cursor.fetchone()
if last_user and last_user[0]:
    id_entry.insert(0, last_user[0])
else:
    id_entry.insert(0, '1A796518')

btn_frame = tk.Frame(login_window, bg="#1e3d59")
btn_frame.pack(pady=20)

tk.Button(btn_frame, text="Login", command=login,
          font=('Helvetica', 14, 'bold'), bg="green", fg="white", width=12).grid(row=0, column=0, padx=10)
tk.Button(btn_frame, text="Change User ID", command=open_change_userid,
          font=('Helvetica', 14, 'bold'), bg="blue", fg="white", width=12).grid(row=0, column=1, padx=10)
tk.Button(btn_frame, text="Change Password", command=open_change_password,
          font=('Helvetica', 14, 'bold'), bg="purple", fg="white", width=15).grid(row=0, column=2, padx=10)

login_window.bind('<Return>', lambda event: login())
password_entry.bind('<Return>', lambda event: login())

login_window.mainloop()
conn.close()
