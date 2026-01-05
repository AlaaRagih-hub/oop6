import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox

# ================== الصلاحيات ==================
PERMISSIONS = {
    "add": True,
    "edit": True,
    "delete": True
}

# ================== قاعدة البيانات ==================
conn = sqlite3.connect("database.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    email TEXT,
    password TEXT,
    active INTEGER DEFAULT 1
)
""")
conn.commit()

# ================== الدوال ==================
def fetch_data():
    for row in table.get_children():
        table.delete(row)

    cursor.execute("SELECT * FROM users")
    for row in cursor.fetchall():
        table.insert("", tk.END, values=row)


def add_user():
    if not PERMISSIONS["add"]:
        messagebox.showerror("خطأ", "ليس لديك صلاحية الإضافة")
        return

    if username_entry.get() == "" or email_entry.get() == "":
        messagebox.showwarning("تنبيه", "يرجى إدخال جميع البيانات")
        return

    cursor.execute("""
        INSERT INTO users (username, email, password, active)
        VALUES (?, ?, ?, ?)
    """, (
        username_entry.get(),
        email_entry.get(),
        password_entry.get(),
        active_var.get()
    ))
    conn.commit()
    fetch_data()
    clear_fields()


def delete_user():
    if not PERMISSIONS["delete"]:
        messagebox.showerror("خطأ", "ليس لديك صلاحية الحذف")
        return

    selected = table.focus()
    if not selected:
        messagebox.showwarning("تنبيه", "اختر سجل للحذف")
        return

    user_id = table.item(selected)["values"][0]

    if messagebox.askyesno("تأكيد", "هل أنت متأكد من الحذف؟"):
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()
        fetch_data()


def edit_user():
    if not PERMISSIONS["edit"]:
        messagebox.showerror("خطأ", "ليس لديك صلاحية التعديل")
        return

    selected = table.focus()
    if not selected:
        messagebox.showwarning("تنبيه", "اختر سجل للتعديل")
        return

    user_id = table.item(selected)["values"][0]

    cursor.execute("""
        UPDATE users
        SET username=?, email=?, password=?, active=?
        WHERE id=?
    """, (
        username_entry.get(),
        email_entry.get(),
        password_entry.get(),
        active_var.get(),
        user_id
    ))
    conn.commit()
    fetch_data()
    clear_fields()


def select_row(event):
    selected = table.focus()
    if not selected:
        return

    values = table.item(selected)["values"]
    username_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)

    username_entry.insert(0, values[1])
    email_entry.insert(0, values[2])
    password_entry.insert(0, values[3])
    active_var.set(values[4])


def clear_fields():
    username_entry.delete(0, tk.END)
    email_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)
    active_var.set(1)

# ================== الواجهة ==================
root = tk.Tk()
root.title("نظام إدارة المستخدمين")
root.geometry("750x500")

# المدخلات
frame = tk.Frame(root)
frame.pack(pady=10)

tk.Label(frame, text="اسم المستخدم").grid(row=0, column=0)
username_entry = tk.Entry(frame)
username_entry.grid(row=0, column=1)

tk.Label(frame, text="البريد").grid(row=1, column=0)
email_entry = tk.Entry(frame)
email_entry.grid(row=1, column=1)

tk.Label(frame, text="كلمة المرور").grid(row=2, column=0)
password_entry = tk.Entry(frame)
password_entry.grid(row=2, column=1)

active_var = tk.IntVar(value=1)
tk.Checkbutton(frame, text="نشط", variable=active_var).grid(row=3, column=1)

# الأزرار
btn_frame = tk.Frame(root)
btn_frame.pack(pady=10)

tk.Button(btn_frame, text="إضافة", width=12, command=add_user).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="تعديل", width=12, command=edit_user).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="حذف", width=12, command=delete_user).grid(row=0, column=2, padx=5)

# الجدول
columns = ("id", "username", "email", "password", "active")
table = ttk.Treeview(root, columns=columns, show="headings")

for col in columns:
    table.heading(col, text=col)
    table.column(col, width=130)

table.pack(fill=tk.BOTH, expand=True)
table.bind("<ButtonRelease-1>", select_row)

fetch_data()
root.mainloop()
