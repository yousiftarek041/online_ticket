import customtkinter as ctk
import mysql.connector
from mysql.connector import Error
import bcrypt
import re
import threading
import logging
from tkinter import messagebox
import tkinter as tk
_orig_after = tk.Misc.after
def _safe_after(self, ms, func=None, *args):
    try:
        return _orig_after(self, ms, func, *args)
    except Exception:
        pass
tk.Misc.after = _safe_after

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('ticketsystem.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ─────────────────────────────────────────────────────────────
#  DATABASE MANAGER
# ─────────────────────────────────────────────────────────────
class DatabaseManager:
    @staticmethod
    def get_connection():
        config = {
            "host": "localhost",
            "port": 3306,
            "user": "root",
            "password": "1234",
            "database": "Online_Ticket_Booking_System",
            "charset": "utf8mb4",
            "autocommit": False
        }
        try:
            return mysql.connector.connect(**config)
        except Error as e:
            logger.error(f"Connection Error: {e}")
            messagebox.showerror("Database Error", f"Connection failed:\n{str(e)}")
            return None

    @staticmethod
    def execute_query(query, params=None, fetch=False):
        conn = DatabaseManager.get_connection()
        if not conn:
            return None
        try:
            cursor = conn.cursor(dictionary=True)
            cursor.execute(query, params or ())
            if fetch:
                return cursor.fetchall()
            conn.commit()
            return cursor.lastrowid
        except Error as e:
            conn.rollback()
            logger.error(f"Query Error: {e}")
            messagebox.showerror("Query Error", str(e))
            return None
        finally:
            conn.close()


# ─────────────────────────────────────────────────────────────
#  AUTH SCREEN
# ─────────────────────────────────────────────────────────────
class AuthScreen(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Tickets System")
        self.geometry("480x700")
        self.resizable(False, False)
        self.result = None
        self.configure(fg_color="#0f172a")
        self._build_header()
        self.form_frame = ctk.CTkScrollableFrame(self, fg_color="#0f172a", corner_radius=0)
        self.form_frame.pack(fill="both", expand=True)
        self.build_login_form()

    def verify_password(self, password, hashed):
        try:
            return bcrypt.checkpw(password.encode(), hashed.encode())
        except Exception:
            return False

    def validate_email(self, email):
        return bool(re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email))

    def _build_header(self):
        hdr = ctk.CTkFrame(self, fg_color="#1e293b", corner_radius=0, height=160)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        ctk.CTkLabel(hdr, text="🎟", font=ctk.CTkFont(size=48)).pack(pady=(24, 2))
        ctk.CTkLabel(hdr, text="Tickets Booking System",
                     font=ctk.CTkFont(size=21, weight="bold"), text_color="white").pack()
        ctk.CTkLabel(hdr, text="Book your next experience",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(pady=(2, 0))

    def _clear_form(self):
        for w in self.form_frame.winfo_children():
            w.destroy()

    def _field(self, parent, label, placeholder, show=None):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#cbd5e1", anchor="w").pack(fill="x", padx=50, pady=(8, 2))
        var = ctk.StringVar()
        entry = ctk.CTkEntry(parent, textvariable=var, placeholder_text=placeholder,
                             height=44, fg_color="#1e293b", border_color="#334155",
                             text_color="white", show=show or "")
        entry.pack(fill="x", padx=50, pady=(0, 4))
        return var, entry

    def build_login_form(self):
        self._clear_form()
        self.geometry("480x650")
        ctk.CTkLabel(self.form_frame, text="Sign In",
                     font=ctk.CTkFont(size=26, weight="bold"), text_color="white").pack(pady=(28, 4))
        ctk.CTkLabel(self.form_frame, text="Welcome back!",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8").pack(pady=(0, 18))

        self.email_var, _ = self._field(self.form_frame, "Email Address", "you@example.com")
        self.pass_var, self.pass_entry = self._field(self.form_frame, "Password", "••••••••", show="*")

        show_var = ctk.BooleanVar()
        ctk.CTkCheckBox(self.form_frame, text="Show Password", variable=show_var,
                        font=ctk.CTkFont(size=12), text_color="#94a3b8",
                        command=lambda: self.pass_entry.configure(
                            show="" if show_var.get() else "*")).pack(anchor="w", padx=52, pady=4)

        self.login_btn = ctk.CTkButton(
            self.form_frame, text="LOGIN", height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#10b981", hover_color="#059669", corner_radius=12,
            command=self.handle_login)
        self.login_btn.pack(fill="x", padx=50, pady=18)

        ctk.CTkFrame(self.form_frame, fg_color="#334155", height=1).pack(fill="x", padx=50, pady=6)
        ctk.CTkLabel(self.form_frame, text="Don't have an account?",
                     font=ctk.CTkFont(size=13), text_color="#64748b").pack(pady=(8, 4))
        ctk.CTkButton(self.form_frame, text="Create Account", height=44,
                      fg_color="transparent", border_color="#475569", border_width=1,
                      text_color="#94a3b8", hover_color="#1e293b", corner_radius=12,
                      command=self.build_register_form).pack(fill="x", padx=50, pady=(0, 20))

    def handle_login(self):
        email    = self.email_var.get().strip()
        password = self.pass_var.get().strip()
        if not email or not password:
            messagebox.showwarning("Warning", "Please fill all fields"); return
        if not self.validate_email(email):
            messagebox.showerror("Error", "Invalid email format"); return

        self.login_btn.configure(text="Loading...", state="disabled")

        def process():
            conn = DatabaseManager.get_connection()
            if not conn:
                self.after(0, lambda: self.login_btn.configure(text="LOGIN", state="normal"))
                return
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute(
                    "SELECT Admin_id, Admin_name, Email, Password_hash FROM Admins WHERE Email=%s",
                    (email,))
                admin = cursor.fetchone()
                if admin and self.verify_password(password, admin['Password_hash']):
                    self.result = {"role": "admin", "data": admin}
                    self.after(0, self._open_dashboard)
                    return

                cursor.execute(
                    "SELECT Customer_id, First_name, Last_name, User_name, Age, Email, Phone, "
                    "Password_hash, Created_at FROM Customers WHERE Email=%s", (email,))
                customer = cursor.fetchone()
                if customer and self.verify_password(password, customer['Password_hash']):
                    self.result = {"role": "user", "data": customer}
                    self.after(0, self._open_dashboard)
                    return

                self.after(0, lambda: messagebox.showerror("Login Failed", "Invalid email or password!"))
            except mysql.connector.Error as db_err:
                msg = str(db_err)
                self.after(0, lambda: messagebox.showerror("Database Error", msg))
            finally:
                conn.close()
                self.after(0, self._reset_login_btn)

        threading.Thread(target=process, daemon=True).start()

    def _reset_login_btn(self):
        try:
            self.login_btn.configure(text="LOGIN", state="normal")
        except Exception:
            pass

    def build_register_form(self):
        self._clear_form()
        self.geometry("480x860")
        ctk.CTkLabel(self.form_frame, text="Create Account",
                     font=ctk.CTkFont(size=26, weight="bold"), text_color="white").pack(pady=(26, 4))
        ctk.CTkLabel(self.form_frame, text="Join us today!",
                     font=ctk.CTkFont(size=13), text_color="#94a3b8").pack(pady=(0, 16))

        self.r_fname, _ = self._field(self.form_frame, "First Name",       "Ahmed")
        self.r_lname, _ = self._field(self.form_frame, "Last Name",        "Mohamed")
        self.r_uname, _ = self._field(self.form_frame, "Username",         "ahmed_m")
        self.r_age,   _ = self._field(self.form_frame, "Age",              "18")
        self.r_email, _ = self._field(self.form_frame, "Email Address",    "you@example.com")
        self.r_phone, _ = self._field(self.form_frame, "Phone",            "+201XXXXXXXXX")
        self.r_pass,  _ = self._field(self.form_frame, "Password",         "Min 8 characters", show="*")
        self.r_pass2, _ = self._field(self.form_frame, "Confirm Password", "Repeat password",  show="*")

        self.reg_btn = ctk.CTkButton(
            self.form_frame, text="REGISTER", height=50,
            font=ctk.CTkFont(size=16, weight="bold"),
            fg_color="#3b82f6", hover_color="#2563eb", corner_radius=12,
            command=self.handle_register)
        self.reg_btn.pack(fill="x", padx=50, pady=18)
        ctk.CTkButton(self.form_frame, text="Back to Login", height=40,
                      fg_color="transparent", text_color="#64748b", hover_color="#1e293b",
                      command=self.build_login_form).pack(pady=(0, 20))

    def handle_register(self):
        fname = self.r_fname.get().strip()
        lname = self.r_lname.get().strip()
        uname = self.r_uname.get().strip()
        age   = self.r_age.get().strip()
        email = self.r_email.get().strip()
        phone = self.r_phone.get().strip()
        pwd   = self.r_pass.get().strip()
        pwd2  = self.r_pass2.get().strip()

        if not all([fname, lname, uname, age, email, phone, pwd, pwd2]):
            messagebox.showwarning("Warning", "Please fill all fields"); return
        if not self.validate_email(email):
            messagebox.showerror("Error", "Invalid email format"); return
        if not age.isdigit() or int(age) < 1:
            messagebox.showerror("Error", "Invalid age"); return
        if len(pwd) < 8:
            messagebox.showerror("Error", "Password must be at least 8 characters"); return
        if pwd != pwd2:
            messagebox.showerror("Error", "Passwords do not match"); return

        self.reg_btn.configure(text="Creating...", state="disabled")

        def process():
            conn = DatabaseManager.get_connection()
            if not conn:
                self.after(0, lambda: self.reg_btn.configure(text="REGISTER", state="normal"))
                return
            try:
                cursor = conn.cursor(dictionary=True)
                cursor.execute("SELECT Customer_id FROM Customers WHERE Email=%s", (email,))
                if cursor.fetchone():
                    self.after(0, lambda: messagebox.showerror("Error", "Email already registered!"))
                    return
                cursor.execute("SELECT Customer_id FROM Customers WHERE User_name=%s", (uname,))
                if cursor.fetchone():
                    self.after(0, lambda: messagebox.showerror("Error", "Username already taken!"))
                    return
                hashed = bcrypt.hashpw(pwd.encode(), bcrypt.gensalt()).decode()
                cursor.execute(
                    "INSERT INTO Customers (First_name,Last_name,User_name,Age,Email,Phone,Password_hash) "
                    "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                    (fname, lname, uname, int(age), email, phone, hashed))
                conn.commit()
                self.after(0, lambda: [
                    messagebox.showinfo("Success", f"Account created! Welcome, {fname}!"),
                    self.build_login_form()])
            except mysql.connector.Error as db_err:
                conn.rollback()
                msg = str(db_err)
                self.after(0, lambda: messagebox.showerror("Error", msg))
            finally:
                conn.close()
                try:
                    self.after(0, lambda: self.reg_btn.configure(text="REGISTER", state="normal"))
                except Exception:
                    pass

        threading.Thread(target=process, daemon=True).start()

    def _open_dashboard(self):
        self.destroy()
        Dashboard(self.result).mainloop()


# ─────────────────────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────────────────────
class Dashboard(ctk.CTk):
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info
        self.is_admin  = (user_info['role'] == 'admin')
        self.title("Tickets System - Dashboard")
        self.geometry("1440x900")
        self.minsize(1100, 700)
        self.configure(fg_color="#0f172a")
        self.active_btn = None
        self._build_layout()
        self.show_dashboard()

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.sidebar = ctk.CTkFrame(self, width=260, corner_radius=0, fg_color="#0f172a")
        self.sidebar.grid(row=0, column=0, sticky="nswe")
        self.sidebar.grid_propagate(False)
        self._build_sidebar()
        self.content = ctk.CTkScrollableFrame(self, corner_radius=0, fg_color="#111827")
        self.content.grid(row=0, column=1, sticky="nsew")

    def _build_sidebar(self):
        logo = ctk.CTkFrame(self.sidebar, fg_color="#1e293b", corner_radius=0, height=80)
        logo.pack(fill="x")
        logo.pack_propagate(False)
        ctk.CTkLabel(logo, text="🎟  TicketsPro",
                     font=ctk.CTkFont(size=19, weight="bold"), text_color="white").pack(expand=True)

        data  = self.user_info['data']
        name  = data.get('Admin_name', data.get('First_name', 'User'))
        role  = "Admin" if self.is_admin else "Customer"
        color = "#3b82f6" if self.is_admin else "#10b981"

        card = ctk.CTkFrame(self.sidebar, fg_color="#1e293b", corner_radius=12)
        card.pack(fill="x", padx=14, pady=14)
        av = ctk.CTkFrame(card, width=42, height=42, fg_color=color, corner_radius=21)
        av.pack(side="left", padx=10, pady=10)
        av.pack_propagate(False)
        ctk.CTkLabel(av, text=name[0].upper(),
                     font=ctk.CTkFont(size=17, weight="bold"),
                     text_color="white").place(relx=0.5, rely=0.5, anchor="center")
        info = ctk.CTkFrame(card, fg_color="transparent")
        info.pack(side="left", fill="both", expand=True, pady=8)
        ctk.CTkLabel(info, text=name, font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="white", anchor="w").pack(fill="x")
        ctk.CTkLabel(info, text=role, font=ctk.CTkFont(size=11),
                     text_color=color, anchor="w").pack(fill="x")

        ctk.CTkFrame(self.sidebar, fg_color="#1e293b", height=1).pack(fill="x", padx=14, pady=2)
        self.nav_buttons = {}

        if self.is_admin:
            items = [
                ("📊", "Dashboard",    self.show_dashboard),
                ("🎪", "Events",       self.show_events),
                ("💺", "Seats",        self.show_seats),
                ("🎫", "Tickets",      self.show_tickets),
                ("📋", "Reservations", self.show_reservations),
                ("💳", "Payments",     self.show_payments),
                ("👥", "Users",        self.show_users),
                ("📈", "Reports",      self.show_reports),
            ]
        else:
            items = [
                ("📊", "Dashboard",       self.show_dashboard),
                ("🎪", "Browse Events",   self.show_browse_events),
                ("📋", "My Reservations", self.show_my_reservations),
                ("🎫", "My Tickets",      self.show_my_tickets),
            ]

        for icon, label, cmd in items:
            btn = ctk.CTkButton(
                self.sidebar, text=f"{icon}  {label}", height=44, anchor="w",
                fg_color="transparent", text_color="#94a3b8",
                hover_color="#1e293b", font=ctk.CTkFont(size=14), corner_radius=10,
                command=lambda l=label, c=cmd: [self._set_active(l), c()])
            btn.pack(fill="x", padx=14, pady=3)
            self.nav_buttons[label] = btn

        ctk.CTkFrame(self.sidebar, fg_color="transparent").pack(expand=True)
        ctk.CTkButton(self.sidebar, text="🚪  Logout", height=44,
                      fg_color="#ef4444", hover_color="#dc2626",
                      font=ctk.CTkFont(size=13, weight="bold"), corner_radius=10,
                      command=self._logout).pack(fill="x", padx=14, pady=16)

    def _set_active(self, label):
        if self.active_btn:
            self.active_btn.configure(fg_color="transparent", text_color="#94a3b8")
        btn = self.nav_buttons.get(label)
        if btn:
            btn.configure(fg_color="#1e3a5f", text_color="#60a5fa")
            self.active_btn = btn

    def _logout(self):
        self.destroy()
        AuthScreen().mainloop()

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ── Reusable widgets ──────────────────────────────────
    def _page_header(self, title, subtitle=""):
        hdr = ctk.CTkFrame(self.content, fg_color="#1e293b", corner_radius=14)
        hdr.pack(fill="x", padx=24, pady=(24, 8))
        ctk.CTkLabel(hdr, text=title, font=ctk.CTkFont(size=25, weight="bold"),
                     text_color="white").pack(side="left", padx=22, pady=18)
        if subtitle:
            ctk.CTkLabel(hdr, text=subtitle, font=ctk.CTkFont(size=13),
                         text_color="#64748b").pack(side="left")
        return hdr

    def _stat_card(self, parent, title, value, icon, color):
        card = ctk.CTkFrame(parent, fg_color="#1e293b", corner_radius=14)
        card.pack(side="left", expand=True, fill="both", padx=6, pady=6)
        ctk.CTkLabel(card, text=icon, font=ctk.CTkFont(size=28)).pack(anchor="w", padx=16, pady=(14, 2))
        ctk.CTkLabel(card, text=str(value),
                     font=ctk.CTkFont(size=28, weight="bold"), text_color=color).pack(anchor="w", padx=16)
        ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12),
                     text_color="#64748b").pack(anchor="w", padx=16, pady=(0, 14))

    def _table_header(self, parent, columns):
        hdr = ctk.CTkFrame(parent, fg_color="#1e293b", corner_radius=10)
        hdr.pack(fill="x", pady=(0, 4))
        for label, width in columns:
            ctk.CTkLabel(hdr, text=label, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="#475569", width=width, anchor="w").pack(side="left", padx=8, pady=8)

    def _table_row(self, parent, index):
        bg = "#1e293b" if index % 2 == 0 else "#162032"
        row = ctk.CTkFrame(parent, fg_color=bg, corner_radius=8)
        row.pack(fill="x", pady=2)
        return row

    def _cell(self, row, text, width):
        ctk.CTkLabel(row, text=str(text)[:22], font=ctk.CTkFont(size=12),
                     text_color="#cbd5e1", width=width, anchor="w").pack(side="left", padx=8, pady=8)

    def _status_badge(self, parent, text, color):
        frame = ctk.CTkFrame(parent, fg_color="#1e293b", corner_radius=6, width=100)
        frame.pack(side="left", padx=4, pady=6)
        frame.pack_propagate(False)
        ctk.CTkLabel(frame, text=str(text), font=ctk.CTkFont(size=11),
                     text_color=color).pack(expand=True)

    def _action_btn(self, parent, text, color, hover, cmd):
        ctk.CTkButton(parent, text=text, width=32, height=28, corner_radius=6,
                      fg_color=color, hover_color=hover, command=cmd).pack(side="left", padx=2)

    def _dialog(self, title, width=460, height=520):
        dlg = ctk.CTkToplevel(self)
        dlg.title(title)
        dlg.geometry(f"{width}x{height}")
        dlg.grab_set()
        dlg.configure(fg_color="#0f172a")
        ctk.CTkLabel(dlg, text=title, font=ctk.CTkFont(size=20, weight="bold"),
                     text_color="white").pack(pady=16)
        frame = ctk.CTkScrollableFrame(dlg, fg_color="transparent")
        frame.pack(fill="both", expand=True, padx=24)
        return dlg, frame

    def _dlg_field(self, parent, label, default="", show=None):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=12),
                     text_color="#94a3b8", anchor="w").pack(fill="x", pady=(6, 2))
        var = ctk.StringVar(value=str(default))
        ctk.CTkEntry(parent, textvariable=var, height=40,
                     fg_color="#1e293b", border_color="#334155",
                     text_color="white", show=show or "").pack(fill="x", pady=(0, 4))
        return var

    def _dlg_dropdown(self, parent, label, values, default=None):
        ctk.CTkLabel(parent, text=label, font=ctk.CTkFont(size=12),
                     text_color="#94a3b8", anchor="w").pack(fill="x", pady=(6, 2))
        var = ctk.StringVar(value=default or (values[0] if values else ""))
        ctk.CTkOptionMenu(parent, values=values or ["—"], variable=var,
                          fg_color="#1e293b", button_color="#334155",
                          text_color="white").pack(fill="x", pady=(0, 4))
        return var

    def _dlg_save_btn(self, parent, text, cmd, color="#10b981", hover="#059669"):
        ctk.CTkButton(parent, text=text, height=46, fg_color=color, hover_color=hover,
                      font=ctk.CTkFont(size=14, weight="bold"), command=cmd).pack(fill="x", pady=14)

    def _empty_msg(self, parent, text="No data found."):
        ctk.CTkLabel(parent, text=text, text_color="#64748b",
                     font=ctk.CTkFont(size=14)).pack(pady=30)

    # ─────────────────────────────────────────────────────
    #  DASHBOARD
    # ─────────────────────────────────────────────────────
    def show_dashboard(self):
        self.clear_content()
        self._set_active("Dashboard")
        self._page_header("📊 Dashboard", "Overview")

        def load():
            conn = DatabaseManager.get_connection()
            if not conn:
                return
            try:
                cur = conn.cursor(dictionary=True)
                if self.is_admin:
                    cur.execute("SELECT COUNT(*) AS c FROM Events")
                    total_events = cur.fetchone()['c']
                    cur.execute("SELECT COUNT(*) AS c FROM Tickets")
                    total_tickets = cur.fetchone()['c']
                    cur.execute("SELECT COUNT(*) AS c FROM Customers")
                    total_cust = cur.fetchone()['c']
                    cur.execute("SELECT COALESCE(SUM(Amount),0) AS t FROM Payments WHERE Status='COMPLETED'")
                    revenue = cur.fetchone()['t']
                    cur.execute("""
                        SELECT E.Event_name, COUNT(T.Ticket_id) AS sold
                        FROM Events E LEFT JOIN Tickets T ON E.Event_id=T.Event_id
                        GROUP BY E.Event_id, E.Event_name ORDER BY sold DESC LIMIT 5
                    """)
                    top_events = cur.fetchall()
                    cur.execute("""
                        SELECT C.First_name, C.Last_name, R.Reservation_date,
                               E.Event_name, R.Seat_count, R.Reservation_status
                        FROM Reservation R
                        JOIN Customers C ON R.Customer_id=C.Customer_id
                        JOIN Events E    ON R.Event_id=E.Event_id
                        ORDER BY R.Reservation_date DESC LIMIT 8
                    """)
                    recent = cur.fetchall()
                    self.after(0, lambda: self._render_admin_dashboard(
                        total_events, total_tickets, total_cust, revenue, top_events, recent))
                else:
                    cid = self.user_info['data']['Customer_id']
                    cur.execute("SELECT COUNT(*) AS c FROM Reservation WHERE Customer_id=%s", (cid,))
                    my_res = cur.fetchone()['c']
                    cur.execute("SELECT COUNT(*) AS c FROM Tickets WHERE Customer_id=%s", (cid,))
                    my_tkt = cur.fetchone()['c']
                    cur.execute(
                        "SELECT COALESCE(SUM(Amount),0) AS t FROM Payments "
                        "WHERE Customer_id=%s AND Status='COMPLETED'", (cid,))
                    my_paid = cur.fetchone()['t']
                    cur.execute("SELECT COUNT(*) AS c FROM Events WHERE Event_date >= CURDATE()")
                    upcoming = cur.fetchone()['c']
                    self.after(0, lambda: self._render_user_dashboard(my_res, my_tkt, my_paid, upcoming))
            except Exception as err:
                msg = str(err)
                logger.error(f"Dashboard error: {msg}")
                self.after(0, lambda: messagebox.showerror("Error", msg))
            finally:
                conn.close()

        threading.Thread(target=load, daemon=True).start()

    def _render_admin_dashboard(self, evts, tkts, cust, rev, top_events, recent):
        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=8)
        self._stat_card(row, "Total Events",   evts,          "🎪", "#3b82f6")
        self._stat_card(row, "Tickets Issued", tkts,          "🎫", "#10b981")
        self._stat_card(row, "Customers",      cust,          "👥", "#f59e0b")
        self._stat_card(row, "Revenue (EGP)",  f"{rev:,.0f}", "💰", "#ef4444")

        cols = ctk.CTkFrame(self.content, fg_color="transparent")
        cols.pack(fill="both", expand=True, padx=18, pady=8)
        cols.grid_columnconfigure(0, weight=2)
        cols.grid_columnconfigure(1, weight=1)

        left = ctk.CTkFrame(cols, fg_color="#1e293b", corner_radius=14)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(left, text="Recent Reservations",
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack(
            anchor="w", padx=18, pady=(14, 6))
        hrow = ctk.CTkFrame(left, fg_color="#0f172a", corner_radius=8)
        hrow.pack(fill="x", padx=14, pady=(0, 4))
        for h in ["Customer", "Event", "Date", "Seats", "Status"]:
            ctk.CTkLabel(hrow, text=h, font=ctk.CTkFont(size=11, weight="bold"),
                         text_color="#475569", width=110).pack(side="left", padx=6, pady=6)

        st_colors = {"pending": "#f59e0b", "confirmed": "#10b981", "cancelled": "#ef4444"}
        if recent:
            for i, r in enumerate(recent):
                bg = "#1e293b" if i % 2 == 0 else "#162032"
                rw = ctk.CTkFrame(left, fg_color=bg, corner_radius=6)
                rw.pack(fill="x", padx=14, pady=2)
                name     = f"{r['First_name']} {r['Last_name']}"
                date_str = str(r['Reservation_date'])[:10] if r['Reservation_date'] else "—"
                st       = str(r.get('Reservation_status', ''))
                for val in [name[:14], str(r['Event_name'])[:14], date_str, str(r['Seat_count'] or 0)]:
                    ctk.CTkLabel(rw, text=val, font=ctk.CTkFont(size=12),
                                 text_color="#cbd5e1", width=110).pack(side="left", padx=6, pady=6)
                ctk.CTkLabel(rw, text=st.capitalize(), font=ctk.CTkFont(size=11),
                             text_color=st_colors.get(st, "#64748b"), width=90).pack(side="left", padx=6)
        else:
            ctk.CTkLabel(left, text="No reservations yet", text_color="#475569").pack(pady=20)

        right = ctk.CTkFrame(cols, fg_color="#1e293b", corner_radius=14)
        right.grid(row=0, column=1, sticky="nsew")
        ctk.CTkLabel(right, text="Top Events",
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack(
            anchor="w", padx=18, pady=(14, 6))
        bar_colors = ["#3b82f6", "#10b981", "#f59e0b", "#ef4444", "#8b5cf6"]
        max_sold = max((e['sold'] for e in top_events), default=1) or 1
        for i, ev in enumerate(top_events):
            item = ctk.CTkFrame(right, fg_color="transparent")
            item.pack(fill="x", padx=14, pady=5)
            ctk.CTkLabel(item, text=ev['Event_name'][:20], font=ctk.CTkFont(size=12),
                         text_color="#cbd5e1", anchor="w").pack(fill="x")
            bar_bg = ctk.CTkFrame(item, fg_color="#0f172a", corner_radius=4, height=8)
            bar_bg.pack(fill="x", pady=2)
            bar_bg.update_idletasks()
            w = max(int(bar_bg.winfo_width() * ev['sold'] / max_sold), 6)
            ctk.CTkFrame(bar_bg, fg_color=bar_colors[i % 5],
                         corner_radius=4, height=8, width=w).place(x=0, y=0)
            ctk.CTkLabel(item, text=f"{ev['sold']} tickets",
                         font=ctk.CTkFont(size=11), text_color="#64748b").pack(anchor="e")

    def _render_user_dashboard(self, my_res, my_tkt, my_paid, upcoming):
        data = self.user_info['data']
        name = f"{data.get('First_name','')} {data.get('Last_name','')}".strip()

        banner = ctk.CTkFrame(self.content, fg_color="#1e3a5f", corner_radius=14)
        banner.pack(fill="x", padx=24, pady=(0, 8))
        ctk.CTkLabel(banner, text=f"Welcome back, {name}!",
                     font=ctk.CTkFont(size=18, weight="bold"), text_color="white").pack(
            anchor="w", padx=22, pady=(16, 4))
        ctk.CTkLabel(banner, text="Browse events and book your tickets below.",
                     font=ctk.CTkFont(size=13), text_color="#93c5fd").pack(
            anchor="w", padx=22, pady=(0, 16))

        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=8)
        self._stat_card(row, "My Reservations", my_res,             "📋", "#8b5cf6")
        self._stat_card(row, "My Tickets",       my_tkt,            "🎫", "#10b981")
        self._stat_card(row, "Total Paid (EGP)", f"{my_paid:,.0f}", "💰", "#f59e0b")
        self._stat_card(row, "Upcoming Events",  upcoming,          "🎪", "#3b82f6")

        qa = ctk.CTkFrame(self.content, fg_color="#1e293b", corner_radius=14)
        qa.pack(fill="x", padx=24, pady=8)
        ctk.CTkLabel(qa, text="Quick Actions",
                     font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack(
            anchor="w", padx=18, pady=(14, 8))
        btn_row = ctk.CTkFrame(qa, fg_color="transparent")
        btn_row.pack(fill="x", padx=18, pady=(0, 14))
        ctk.CTkButton(btn_row, text="🎪  Browse Events", height=44,
                      fg_color="#3b82f6", hover_color="#2563eb", corner_radius=10,
                      command=lambda: [self._set_active("Browse Events"), self.show_browse_events()]
                      ).pack(side="left", padx=(0, 8))
        ctk.CTkButton(btn_row, text="📋  My Reservations", height=44,
                      fg_color="#8b5cf6", hover_color="#7c3aed", corner_radius=10,
                      command=lambda: [self._set_active("My Reservations"), self.show_my_reservations()]
                      ).pack(side="left", padx=8)
        ctk.CTkButton(btn_row, text="🎫  My Tickets", height=44,
                      fg_color="#10b981", hover_color="#059669", corner_radius=10,
                      command=lambda: [self._set_active("My Tickets"), self.show_my_tickets()]
                      ).pack(side="left", padx=8)

    # ─────────────────────────────────────────────────────
    #  ADMIN — EVENTS
    # ─────────────────────────────────────────────────────
    def show_events(self):
        self.clear_content()
        self._set_active("Events")
        hdr = self._page_header("🎪 Events", "Manage events")
        ctk.CTkButton(hdr, text="+ Add Event", height=34,
                      fg_color="#3b82f6", hover_color="#2563eb", corner_radius=8,
                      command=self._event_form).pack(side="right", padx=16)
        self._ev_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._ev_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_events()

    def _load_events(self):
        for w in self._ev_box.winfo_children():
            w.destroy()
        threading.Thread(target=lambda: self.after(0, lambda: self._render_events(
            DatabaseManager.execute_query("SELECT * FROM Events ORDER BY Event_date DESC", fetch=True) or []
        )), daemon=True).start()

    def _render_events(self, events):
        cols = [("Event Name", 180), ("Date", 100), ("Venue", 140),
                ("Category", 100), ("Base Price", 85), ("Seats", 60), ("Actions", 90)]
        self._table_header(self._ev_box, cols)
        if not events:
            self._empty_msg(self._ev_box, "No events found."); return
        for i, ev in enumerate(events):
            row = self._table_row(self._ev_box, i)
            self._cell(row, ev.get('Event_name', ''),           180)
            self._cell(row, str(ev.get('Event_date', ''))[:10], 100)
            self._cell(row, ev.get('venue', ''),                140)
            self._cell(row, ev.get('Category', ''),             100)
            self._cell(row, f"EGP {float(ev.get('Price') or 0):,.0f}", 85)
            self._cell(row, ev.get('total_seats', 0),            60)
            acts = ctk.CTkFrame(row, fg_color="transparent")
            acts.pack(side="left", padx=4)
            self._action_btn(acts, "✏", "#1d4ed8", "#1e40af", lambda e=ev: self._event_form(e))
            self._action_btn(acts, "🗑", "#991b1b", "#7f1d1d",
                             lambda eid=ev['Event_id']: self._delete_event(eid))

    # ─────────────────────────────────────────────────────
    #  EVENT FORM  — now with seat type distribution
    # ─────────────────────────────────────────────────────
    def _event_form(self, ev=None):
        title = "Edit Event" if ev else "Add Event"
        dlg, frame = self._dialog(title, 520, 780)

        v_name  = self._dlg_field(frame, "Event Name",        ev.get('Event_name','')           if ev else "")
        v_date  = self._dlg_field(frame, "Date (YYYY-MM-DD)", str(ev.get('Event_date',''))[:10] if ev else "")
        v_venue = self._dlg_field(frame, "Venue",             ev.get('venue','')                if ev else "")
        v_cat   = self._dlg_field(frame, "Category",          ev.get('Category','')             if ev else "")
        v_desc  = self._dlg_field(frame, "Descriptions",      ev.get('Descriptions','')         if ev else "")

        # ── Seat counts per type ──────────────────────────
        ctk.CTkFrame(frame, fg_color="#334155", height=1).pack(fill="x", pady=(10, 6))
        ctk.CTkLabel(frame, text="💺  Seat Distribution",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#60a5fa").pack(anchor="w", pady=(0, 6))

        # Parse existing seats counts if editing
        premium_seats = standard_seats = economy_seats = 0
        if ev:
            existing = DatabaseManager.execute_query(
                "SELECT Seat_type, COUNT(*) AS cnt FROM Seats WHERE Event_id=%s GROUP BY Seat_type",
                (ev['Event_id'],), fetch=True) or []
            for row in existing:
                t = row['Seat_type']
                if t == 'Premium':   premium_seats  = row['cnt']
                elif t == 'Standard': standard_seats = row['cnt']
                elif t == 'Economy':  economy_seats  = row['cnt']

        # Seat type colors for labels
        seat_info = [
            ("Premium  (A1, A2, …)",  "#f59e0b", premium_seats),
            ("Standard (B1, B2, …)",  "#3b82f6", standard_seats),
            ("Economy  (C1, C2, …)",  "#10b981", economy_seats),
        ]
        seat_vars = []
        for lbl, clr, default_val in seat_info:
            row_f = ctk.CTkFrame(frame, fg_color="transparent")
            row_f.pack(fill="x", pady=3)
            ctk.CTkLabel(row_f, text=lbl, font=ctk.CTkFont(size=12),
                         text_color=clr, width=200, anchor="w").pack(side="left")
            var = ctk.StringVar(value=str(default_val))
            ctk.CTkEntry(row_f, textvariable=var, width=80, height=34,
                         fg_color="#1e293b", border_color="#334155",
                         text_color="white").pack(side="left", padx=8)
            ctk.CTkLabel(row_f, text="seats", font=ctk.CTkFont(size=11),
                         text_color="#64748b").pack(side="left")
            seat_vars.append(var)

        v_premium_seats, v_standard_seats, v_economy_seats = seat_vars

        # ── Prices per type ──────────────────────────────
        ctk.CTkFrame(frame, fg_color="#334155", height=1).pack(fill="x", pady=(10, 6))
        ctk.CTkLabel(frame, text="💰  Pricing per Seat Type",
                     font=ctk.CTkFont(size=13, weight="bold"),
                     text_color="#60a5fa").pack(anchor="w", pady=(0, 6))

        # Fetch existing prices if editing
        premium_price = standard_price = economy_price = ""
        if ev:
            base = float(ev.get('Price') or 0)
            premium_price  = str(int(base * 1.5))  # default suggestion only
            standard_price = str(int(base))
            economy_price  = str(int(base * 0.6))

        price_info = [
            ("Premium price  (EGP)",  "#f59e0b", premium_price),
            ("Standard price (EGP)",  "#3b82f6", standard_price),
            ("Economy price  (EGP)",  "#10b981", economy_price),
        ]
        price_vars = []
        for lbl, clr, default_val in price_info:
            row_f = ctk.CTkFrame(frame, fg_color="transparent")
            row_f.pack(fill="x", pady=3)
            ctk.CTkLabel(row_f, text=lbl, font=ctk.CTkFont(size=12),
                         text_color=clr, width=200, anchor="w").pack(side="left")
            var = ctk.StringVar(value=str(default_val))
            ctk.CTkEntry(row_f, textvariable=var, width=100, height=34,
                         fg_color="#1e293b", border_color="#334155",
                         text_color="white").pack(side="left", padx=8)
            price_vars.append(var)

        v_premium_price, v_standard_price, v_economy_price = price_vars

        def save():
            if not v_name.get() or not v_date.get() or not v_venue.get():
                messagebox.showwarning("Warning", "Fill required fields", parent=dlg); return
            try:
                n_premium  = int(v_premium_seats.get()  or 0)
                n_standard = int(v_standard_seats.get() or 0)
                n_economy  = int(v_economy_seats.get()  or 0)
                total      = n_premium + n_standard + n_economy

                p_premium  = float(v_premium_price.get()  or 0)
                p_standard = float(v_standard_price.get() or 0)
                p_economy  = float(v_economy_price.get()  or 0)

                # Use standard price as the event base price
                base_price = p_standard if p_standard > 0 else max(p_premium, p_economy, 1)

                if ev:
                    DatabaseManager.execute_query(
                        "UPDATE Events SET Event_name=%s, Event_date=%s, venue=%s, Category=%s, "
                        "Price=%s, total_seats=%s, Descriptions=%s WHERE Event_id=%s",
                        (v_name.get(), v_date.get(), v_venue.get(), v_cat.get(),
                         base_price, total, v_desc.get(), ev['Event_id']))
                    self._regenerate_seats_typed(
                        ev['Event_id'],
                        n_premium, n_standard, n_economy,
                        p_premium, p_standard, p_economy)
                else:
                    DatabaseManager.execute_query(
                        "INSERT INTO Events (Event_name,Event_date,venue,Category,Price,total_seats,Descriptions) "
                        "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                        (v_name.get(), v_date.get(), v_venue.get(), v_cat.get(),
                         base_price, total, v_desc.get()))
                    res = DatabaseManager.execute_query(
                        "SELECT Event_id FROM Events WHERE Event_name=%s ORDER BY Event_id DESC LIMIT 1",
                        (v_name.get(),), fetch=True)
                    if res:
                        self._regenerate_seats_typed(
                            res[0]['Event_id'],
                            n_premium, n_standard, n_economy,
                            p_premium, p_standard, p_economy)
                dlg.destroy()
                self._load_events()
            except ValueError:
                messagebox.showerror("Error", "Seat counts and prices must be numbers", parent=dlg)
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=dlg)

        self._dlg_save_btn(frame, "Save Event", save)

    # ─────────────────────────────────────────────────────
    #  Generate seats split by type  (Premium A…, Standard B…, Economy C…)
    # ─────────────────────────────────────────────────────
    def _regenerate_seats_typed(self, event_id,
                                 n_premium, n_standard, n_economy,
                                 p_premium, p_standard, p_economy):
    
        locked = DatabaseManager.execute_query(
            "SELECT Seat_number, Seat_type FROM Seats "
            "WHERE Event_id=%s AND Seat_status != 'available'",
            (event_id,), fetch=True) or []

        
        locked_premium  = {s['Seat_number'] for s in locked if s['Seat_type'] == 'Premium'}
        locked_standard = {s['Seat_number'] for s in locked if s['Seat_type'] == 'Standard'}
        locked_economy  = {s['Seat_number'] for s in locked if s['Seat_type'] == 'Economy'}

        
        DatabaseManager.execute_query(
            "DELETE FROM Seats WHERE Event_id=%s AND Seat_status='available'",
            (event_id,))

        
        count = 0
        i = 1
        while count < n_premium:
            seat_num = f"A{i}"
            if seat_num not in locked_premium:  
                DatabaseManager.execute_query(
                    "INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) "
                    "VALUES (%s, %s, 'Premium', 'available')",
                    (event_id, seat_num))
                count += 1
            i += 1

        # Standard → B1, B2, ...
        count = 0
        i = 1
        while count < n_standard:
            seat_num = f"B{i}"
            if seat_num not in locked_standard:
                DatabaseManager.execute_query(
                    "INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) "
                    "VALUES (%s, %s, 'Standard', 'available')",
                    (event_id, seat_num))
                count += 1
            i += 1

        
        count = 0
        i = 1
        while count < n_economy:
            seat_num = f"C{i}"
            if seat_num not in locked_economy:
                DatabaseManager.execute_query(
                    "INSERT INTO Seats (Event_id, Seat_number, Seat_type, Seat_status) "
                    "VALUES (%s, %s, 'Economy', 'available')",
                    (event_id, seat_num))
                count += 1
            i += 1
    def _delete_event(self, eid):
        if messagebox.askyesno("Confirm", "Delete this event?"):
            result = DatabaseManager.execute_query(
                "SELECT COUNT(*) as count FROM Tickets WHERE Event_id=%s", (eid,), fetch=True)
            if result and result[0]['count'] > 0:
                messagebox.showwarning("Warning", "Cannot delete event with issued tickets.")
            else:
                DatabaseManager.execute_query("DELETE FROM Reservation WHERE Event_id=%s", (eid,))
                DatabaseManager.execute_query("DELETE FROM Seats WHERE Event_id=%s", (eid,))
                DatabaseManager.execute_query("DELETE FROM Events WHERE Event_id=%s", (eid,))
            self._load_events()

    # ─────────────────────────────────────────────────────
    #  ADMIN — SEATS
    # ─────────────────────────────────────────────────────
    def show_seats(self):
        self.clear_content()
        self._set_active("Seats")
        hdr = self._page_header("💺 Seats", "Seat management")
 
        # ── Filter bar ───────────────────────────────────────────
        filter_bar = ctk.CTkFrame(self.content, fg_color="#1e293b", corner_radius=10)
        filter_bar.pack(fill="x", padx=24, pady=(0, 6))
 
        # Event filter
        ctk.CTkLabel(filter_bar, text="Event:",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(side="left", padx=(14,4), pady=10)
        events = DatabaseManager.execute_query(
            "SELECT Event_id, Event_name FROM Events ORDER BY Event_name", fetch=True) or []
        ev_opts = ["All Events"] + [f"{e['Event_name']} (#{e['Event_id']})" for e in events]
        self._seat_ev_var = ctk.StringVar(value="All Events")
        ctk.CTkOptionMenu(filter_bar, values=ev_opts,
                          variable=self._seat_ev_var,
                          width=200, fg_color="#0f172a",
                          button_color="#334155", text_color="white",
                          command=lambda _: self._seats_refresh()
                          ).pack(side="left", padx=4, pady=8)
 
        # Status filter
        ctk.CTkLabel(filter_bar, text="Status:",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(side="left", padx=(14,4))
        self._seat_st_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(filter_bar, values=["All", "available", "reserved", "booked", "sold"],
                          variable=self._seat_st_var,
                          width=120, fg_color="#0f172a",
                          button_color="#334155", text_color="white",
                          command=lambda _: self._seats_refresh()
                          ).pack(side="left", padx=4, pady=8)
 
        # Type filter
        ctk.CTkLabel(filter_bar, text="Type:",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(side="left", padx=(14,4))
        self._seat_type_var = ctk.StringVar(value="All")
        ctk.CTkOptionMenu(filter_bar, values=["All", "Premium", "Standard", "Economy"],
                          variable=self._seat_type_var,
                          width=120, fg_color="#0f172a",
                          button_color="#334155", text_color="white",
                          command=lambda _: self._seats_refresh()
                          ).pack(side="left", padx=4, pady=8)
 
        # Search
        ctk.CTkLabel(filter_bar, text="Seat #:",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(side="left", padx=(14,4))
        self._seat_search_var = ctk.StringVar()
        search_e = ctk.CTkEntry(filter_bar, textvariable=self._seat_search_var,
                                width=100, fg_color="#0f172a",
                                border_color="#334155", text_color="white",
                                placeholder_text="A1…")
        search_e.pack(side="left", padx=4, pady=8)
        search_e.bind("<Return>", lambda _: self._seats_refresh())
 
        ctk.CTkButton(filter_bar, text="Search", width=70, height=32,
                      fg_color="#3b82f6", hover_color="#2563eb",
                      command=self._seats_refresh
                      ).pack(side="left", padx=8, pady=8)
 
        # ── Summary strip ─────────────────────────────────────────
        self._seat_summary_lbl = ctk.CTkLabel(
            self.content, text="", font=ctk.CTkFont(size=12),
            text_color="#64748b")
        self._seat_summary_lbl.pack(padx=24, anchor="w", pady=(0,4))
 
        # ── Table container ───────────────────────────────────────
        self._seat_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._seat_box.pack(fill="both", expand=True, padx=24, pady=(0,8))
 
        # ── Pagination nav ────────────────────────────────────────
        nav = ctk.CTkFrame(self.content, fg_color="transparent")
        nav.pack(fill="x", padx=24, pady=(0,12))
 
        self._seat_page     = 0
        self._seat_page_lbl = ctk.CTkLabel(nav, text="Page 1",
                                           font=ctk.CTkFont(size=12), text_color="#64748b")
 
        def prev_page():
            if self._seat_page > 0:
                self._seat_page -= 1
                self._load_seats()
 
        def next_page():
            self._seat_page += 1
            self._load_seats()
 
        ctk.CTkButton(nav, text="◄ Prev", width=80, height=30,
                      fg_color="#1e293b", hover_color="#334155",
                      text_color="#94a3b8", font=ctk.CTkFont(size=12),
                      command=prev_page).pack(side="left", padx=4)
        self._seat_page_lbl.pack(side="left", padx=12)
        ctk.CTkButton(nav, text="Next ►", width=80, height=30,
                      fg_color="#1e293b", hover_color="#334155",
                      text_color="#94a3b8", font=ctk.CTkFont(size=12),
                      command=next_page).pack(side="left", padx=4)
 
        self._seats_refresh()
 
    def _seats_refresh(self):
        """إعادة تعيين الصفحة للأولى ثم تحميل"""
        self._seat_page = 0
        self._load_seats()
 
    def _load_seats(self):
        """FIX: Paginated + filtered query — 50 صف فقط"""
        PAGE  = 50
        OFFSET = self._seat_page * PAGE
 
        # بناء الـ WHERE conditions
        conditions = []
        params     = []
 
        ev_val = self._seat_ev_var.get()
        if ev_val != "All Events":
            eid = int(ev_val.split("#")[-1].rstrip(")"))
            conditions.append("S.Event_id = %s")
            params.append(eid)
 
        st_val = self._seat_st_var.get()
        if st_val != "All":
            conditions.append("S.Seat_status = %s")
            params.append(st_val)
 
        type_val = self._seat_type_var.get()
        if type_val != "All":
            conditions.append("S.Seat_type = %s")
            params.append(type_val)
 
        search_val = self._seat_search_var.get().strip()
        if search_val:
            conditions.append("S.Seat_number LIKE %s")
            params.append(f"%{search_val}%")
 
        where = ("WHERE " + " AND ".join(conditions)) if conditions else ""
 
        # Query مع COUNT للـ summary
        count_sql = f"""
            SELECT
                COUNT(*) AS total,
                SUM(CASE WHEN S.Seat_status='available' THEN 1 ELSE 0 END) AS avl,
                SUM(CASE WHEN S.Seat_status='sold'      THEN 1 ELSE 0 END) AS sold,
                SUM(CASE WHEN S.Seat_status='booked'    THEN 1 ELSE 0 END) AS booked,
                SUM(CASE WHEN S.Seat_status='reserved'  THEN 1 ELSE 0 END) AS reserved
            FROM Seats S
            JOIN Events E ON S.Event_id = E.Event_id
            {where}
        """
        data_sql = f"""
            SELECT S.Seat_id, S.Seat_number, S.Seat_type, S.Seat_status,
                   E.Event_name, E.Event_id
            FROM Seats S
            JOIN Events E ON S.Event_id = E.Event_id
            {where}
            ORDER BY E.Event_id, S.Seat_type, S.Seat_number
            LIMIT {PAGE} OFFSET {OFFSET}
        """
 
        # Clear جدول قديم فوراً
        for w in self._seat_box.winfo_children():
            w.destroy()
 
        # Loading indicator
        loading_lbl = ctk.CTkLabel(self._seat_box, text="⏳ Loading...",
                                   font=ctk.CTkFont(size=14), text_color="#64748b")
        loading_lbl.pack(pady=30)
 
        # FIX: حفظ ref للـ box عشان نتحقق لو اتمسح
        box_ref = self._seat_box
 
        def fetch():
            conn = DatabaseManager.get_connection()
            if not conn:
                return
            try:
                cur = conn.cursor(dictionary=True)
 
                # Summary
                cur.execute(count_sql, params)
                summary = cur.fetchone()
 
                # Data
                cur.execute(data_sql, params)
                rows = cur.fetchall()
 
                # FIX: تحقق إن الـ widget لسه موجود قبل after()
                def render():
                    try:
                        if not box_ref.winfo_exists():
                            return
                    except Exception:
                        return
                    self._render_seats(rows, summary, PAGE, OFFSET)
 
                self.after(0, render)
 
            except Exception as err:
                msg = str(err)
                logger.error(f"Seats load error: {msg}")
 
                def show_err():
                    try:
                        if not box_ref.winfo_exists():
                            return
                    except Exception:
                        return
                    self.after(0, lambda: messagebox.showerror("Error", msg))
 
                self.after(0, show_err)
            finally:
                conn.close()
 
        import threading
        threading.Thread(target=fetch, daemon=True).start()
 
    def _render_seats(self, seats, summary, page_size, offset):
        """FIX: يرسم 50 صف فقط — سريع جداً"""
        # Clear loading
        for w in self._seat_box.winfo_children():
            w.destroy()
 
        # Update summary
        if summary:
            total   = summary.get('total', 0) or 0
            avl     = summary.get('avl', 0)   or 0
            sold    = summary.get('sold', 0)   or 0
            booked  = summary.get('booked', 0) or 0
            reserved= summary.get('reserved',0)or 0
            page_num = (offset // page_size) + 1
            shown_from = offset + 1
            shown_to   = min(offset + len(seats), total)
            self._seat_summary_lbl.configure(
                text=f"Total: {total}  |  Available: {avl}  |  "
                     f"Sold: {sold}  |  Booked: {booked}  |  Reserved: {reserved}"
                     f"  ——  Showing {shown_from}–{shown_to} of {total}")
            self._seat_page_lbl.configure(text=f"Page {page_num}")
 
        if not seats:
            self._empty_msg(self._seat_box, "No seats match your filters.")
            return
 
        # Table headers
        cols = [("Seat No.", 100), ("Event", 220), ("Type", 110), ("Status", 120)]
        self._table_header(self._seat_box, cols)
 
        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}
        st_colors   = {
            "available": "#10b981", "reserved": "#f59e0b",
            "booked":    "#f97316", "sold":     "#ef4444",
        }
 
        for i, s in enumerate(seats):
            row = self._table_row(self._seat_box, i)
            stype = s.get('Seat_type', '')
 
            # Seat number — colored by type
            ctk.CTkLabel(row, text=str(s.get('Seat_number', '')),
                         font=ctk.CTkFont(size=12, weight="bold"),
                         text_color=type_colors.get(stype, "#cbd5e1"),
                         width=100, anchor="w").pack(side="left", padx=8, pady=7)
 
            self._cell(row, s.get('Event_name', ''), 220)
 
            # Type badge
            ft = ctk.CTkFrame(row, fg_color="#0f172a", corner_radius=6, width=100)
            ft.pack(side="left", padx=4, pady=5)
            ft.pack_propagate(False)
            ctk.CTkLabel(ft, text=stype, font=ctk.CTkFont(size=11),
                         text_color=type_colors.get(stype, "#cbd5e1")).pack(expand=True)
 
            # Status badge
            st = str(s.get('Seat_status', 'available'))
            self._status_badge(row, st.capitalize(), st_colors.get(st, "#64748b"))
 
    # ─────────────────────────────────────────────────────
    #  ADMIN — TICKETS
    # ─────────────────────────────────────────────────────
    def show_tickets(self):
        self.clear_content()
        self._set_active("Tickets")
        hdr = self._page_header("🎫 Tickets", "All issued tickets")
        ctk.CTkButton(hdr, text="+ Issue Ticket", height=34,
                      fg_color="#10b981", hover_color="#059669", corner_radius=8,
                      command=self._issue_ticket_dialog).pack(side="right", padx=16)
        self._tkt_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._tkt_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_tickets_admin()

    def _load_tickets_admin(self):
        for w in self._tkt_box.winfo_children():
            w.destroy()

        def fetch():
            data = DatabaseManager.execute_query("""
                SELECT T.*, E.Event_name, C.First_name, C.Last_name, S.Seat_number, S.Seat_type
                FROM Tickets T
                JOIN Events    E ON T.Event_id=E.Event_id
                JOIN Customers C ON T.Customer_id=C.Customer_id
                JOIN Seats     S ON T.Seat_id=S.Seat_id
                ORDER BY T.Ticket_id DESC
            """, fetch=True)
            self.after(0, lambda: self._render_tickets(data or [], admin=True))

        threading.Thread(target=fetch, daemon=True).start()

    def _render_tickets(self, tickets, admin=False):
        box = self._tkt_box if admin else self._my_tkt_box
        cols = [("Ticket #", 75), ("Event", 160), ("Customer", 140),
                ("Seat", 65), ("Type", 90), ("Price", 95), ("Total", 95), ("Date", 105)]
        if admin:
            cols.append(("Actions", 60))
        self._table_header(box, cols)
        if not tickets:
            self._empty_msg(box, "No tickets found."); return
        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}
        for i, t in enumerate(tickets):
            row = self._table_row(box, i)
            self._cell(row, f"#{t['Ticket_id']}",                               75)
            self._cell(row, t.get('Event_name', ''),                            160)
            self._cell(row, f"{t.get('First_name','')} {t.get('Last_name','')}", 140)
            self._cell(row, t.get('Seat_number', ''),                            65)
            # Ticket type with colour
            ttype = str(t.get('Ticket_type', ''))
            frame_t = ctk.CTkFrame(row, fg_color="#1e293b", corner_radius=6, width=84)
            frame_t.pack(side="left", padx=4, pady=6)
            frame_t.pack_propagate(False)
            ctk.CTkLabel(frame_t, text=ttype, font=ctk.CTkFont(size=11),
                         text_color=type_colors.get(ttype, "#cbd5e1")).pack(expand=True)
            self._cell(row, f"EGP {t.get('Price',0):,.0f}",                     95)
            self._cell(row, f"EGP {t.get('Total_amount',0):,.0f}",              95)
            self._cell(row, str(t.get('Purchase_date',''))[:10],                105)
            if admin:
                acts = ctk.CTkFrame(row, fg_color="transparent")
                acts.pack(side="left", padx=4)
                self._action_btn(acts, "🗑", "#991b1b", "#7f1d1d",
                                 lambda tid=t['Ticket_id']: self._delete_ticket(tid))

    def _issue_ticket_dialog(self):
        dlg, frame = self._dialog("Issue Ticket", 460, 500)
        events    = DatabaseManager.execute_query("SELECT Event_id,Event_name FROM Events", fetch=True) or []
        customers = DatabaseManager.execute_query(
            "SELECT Customer_id,First_name,Last_name FROM Customers", fetch=True) or []
        seats     = DatabaseManager.execute_query(
            "SELECT Seat_id,Seat_number,Seat_type,Event_id FROM Seats WHERE Seat_status='available'",
            fetch=True) or []
        ev_lbl = [f"{e['Event_name']} (#{e['Event_id']})" for e in events]
        cu_lbl = [f"{c['First_name']} {c['Last_name']} (#{c['Customer_id']})" for c in customers]
        se_lbl = [f"[{s['Seat_type']}] {s['Seat_number']} Ev#{s['Event_id']} (#{s['Seat_id']})" for s in seats]
        v_ev   = self._dlg_dropdown(frame, "Event",          ev_lbl or ["No events"])
        v_cu   = self._dlg_dropdown(frame, "Customer",       cu_lbl or ["No customers"])
        v_se   = self._dlg_dropdown(frame, "Available Seat", se_lbl or ["No seats"])
        v_price = self._dlg_field(frame, "Price (EGP)", "0")
        v_total = self._dlg_field(frame, "Total Amount (EGP)", "0")

        def save():
            if not events or not customers or not seats:
                messagebox.showwarning("Warning", "Missing data", parent=dlg); return
            try:
                eid  = events[ev_lbl.index(v_ev.get()) if v_ev.get() in ev_lbl else 0]['Event_id']
                cid  = customers[cu_lbl.index(v_cu.get()) if v_cu.get() in cu_lbl else 0]['Customer_id']
                sidx = se_lbl.index(v_se.get()) if v_se.get() in se_lbl else 0
                sid  = seats[sidx]['Seat_id']
                # Ticket type comes from the seat type
                ttype = seats[sidx]['Seat_type']
                DatabaseManager.execute_query(
                    "INSERT INTO Tickets (Event_id,Customer_id,Seat_id,Ticket_type,Price,Total_amount) "
                    "VALUES (%s,%s,%s,%s,%s,%s)",
                    (eid, cid, sid, ttype,
                     float(v_price.get() or 0), float(v_total.get() or 0)))
                DatabaseManager.execute_query(
                    "UPDATE Seats SET Seat_status='sold' WHERE Seat_id=%s", (sid,))
                dlg.destroy()
                self._load_tickets_admin()
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=dlg)

        self._dlg_save_btn(frame, "Issue Ticket", save)

    def _delete_ticket(self, tid):
        if messagebox.askyesno("Confirm", "Delete this ticket?"):
            rows = DatabaseManager.execute_query(
                "SELECT Seat_id FROM Tickets WHERE Ticket_id=%s", (tid,), fetch=True)
            if rows:
                DatabaseManager.execute_query(
                    "UPDATE Seats SET Seat_status='available' WHERE Seat_id=%s",
                    (rows[0]['Seat_id'],))
            DatabaseManager.execute_query("DELETE FROM Payments WHERE Ticket_id=%s", (tid,))
            DatabaseManager.execute_query("DELETE FROM Tickets WHERE Ticket_id=%s", (tid,))
            self._load_tickets_admin()

    # ─────────────────────────────────────────────────────
    #  ADMIN — RESERVATIONS
    # ─────────────────────────────────────────────────────
    def show_reservations(self):
        self.clear_content()
        self._set_active("Reservations")
        self._page_header("📋 Reservations", "All reservations")
        self._res_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._res_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_reservations_admin()

    def _load_reservations_admin(self):
        for w in self._res_box.winfo_children():
            w.destroy()

        def fetch():
            data = DatabaseManager.execute_query("""
                SELECT R.*, E.Event_name, C.First_name, C.Last_name,
                       S.Seat_number, S.Seat_type
                FROM Reservation R
                JOIN Events    E ON R.Event_id=E.Event_id
                JOIN Customers C ON R.Customer_id=C.Customer_id
                JOIN Seats     S ON R.Seat_id=S.Seat_id
                ORDER BY R.Reservation_date DESC
            """, fetch=True)
            self.after(0, lambda: self._render_reservations(data or [], admin=True))

        threading.Thread(target=fetch, daemon=True).start()

    def _render_reservations(self, rows, admin=False):
        box = self._res_box if admin else self._my_res_box
        cols = [("Res #", 55), ("Event", 170), ("Customer", 140),
                ("Seat", 65), ("Type", 90), ("Date", 120), ("Status", 100)]
        if not admin:
            cols.append(("Action", 80))
        if admin:
            cols.append(("Actions", 90))
        self._table_header(box, cols)
        if not rows:
            self._empty_msg(box, "No reservations found."); return

        st_colors   = {"pending": "#f59e0b", "confirmed": "#10b981", "cancelled": "#ef4444"}
        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}
        for i, r in enumerate(rows):
            row = self._table_row(box, i)
            self._cell(row, f"#{r['Reservation_id']}",                             55)
            self._cell(row, r.get('Event_name', ''),                              170)
            self._cell(row, f"{r.get('First_name','')} {r.get('Last_name','')}",  140)
            self._cell(row, r.get('Seat_number', ''),                              65)
            # Seat type badge
            stype = str(r.get('Seat_type', ''))
            frame_t = ctk.CTkFrame(row, fg_color="#1e293b", corner_radius=6, width=84)
            frame_t.pack(side="left", padx=4, pady=6)
            frame_t.pack_propagate(False)
            ctk.CTkLabel(frame_t, text=stype, font=ctk.CTkFont(size=11),
                         text_color=type_colors.get(stype, "#cbd5e1")).pack(expand=True)
            self._cell(row, str(r.get('Reservation_date', ''))[:16], 120)
            st = str(r.get('Reservation_status', ''))
            self._status_badge(row, st.capitalize(), st_colors.get(st, "#64748b"))

            if not admin:
                acts = ctk.CTkFrame(row, fg_color="transparent")
                acts.pack(side="left", padx=4)
                if st == "pending":
                    ctk.CTkButton(
                        acts, text="💳 Pay", width=72, height=28, corner_radius=6,
                        fg_color="#10b981", hover_color="#059669",
                        font=ctk.CTkFont(size=11, weight="bold"),
                        command=lambda res=r: self._pay_reservation_dialog(res)
                    ).pack(side="left", padx=2)

            if admin:
                rid  = r['Reservation_id']
                acts = ctk.CTkFrame(row, fg_color="transparent")
                acts.pack(side="left", padx=4)
                self._action_btn(acts, "✔", "#065f46", "#047857",
                                 lambda id=rid: self._update_res_status(id, "confirmed"))
                self._action_btn(acts, "✖", "#991b1b", "#7f1d1d",
                                 lambda id=rid: self._update_res_status(id, "cancelled"))

    def _update_res_status(self, rid, status):
        DatabaseManager.execute_query(
            "UPDATE Reservation SET Reservation_status=%s WHERE Reservation_id=%s", (status, rid))
        self._load_reservations_admin()

    # ── Pay dialog ────────────────────────────────────────
    def _pay_reservation_dialog(self, res):
        event_data = DatabaseManager.execute_query(
            "SELECT Event_name, Price FROM Events WHERE Event_id=%s",
            (res['Event_id'],), fetch=True)
        if not event_data:
            messagebox.showerror("Error", "Event not found!"); return

        ev    = event_data[0]
        stype = res.get('Seat_type', 'Standard')

        # Determine price from the actual seat type
        price = float(ev.get('Price') or 0)

        dlg, frame = self._dialog(f"Pay — Reservation #{res['Reservation_id']}", 440, 380)

        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}
        ctk.CTkLabel(frame, text=f"Event:      {ev['Event_name']}",
                     font=ctk.CTkFont(size=13, weight="bold"), text_color="#60a5fa").pack(
            anchor="w", pady=(0, 4))
        ctk.CTkLabel(frame, text=f"Seat:       {res.get('Seat_number', '—')}",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(frame, text=f"Seat Type:  {stype}",
                     font=ctk.CTkFont(size=12),
                     text_color=type_colors.get(stype, "#94a3b8")).pack(anchor="w", pady=(0, 4))
        ctk.CTkLabel(frame, text=f"Amount:     EGP {price:,.0f}",
                     font=ctk.CTkFont(size=15, weight="bold"), text_color="#10b981").pack(
            anchor="w", pady=(0, 12))

        v_method = self._dlg_dropdown(frame, "Payment Method",
                                      ["Credit Card", "Debit Card", "Cash", "Online Transfer"])

        def confirm_payment():
            try:
                cid = self.user_info['data']['Customer_id']
                eid = res['Event_id']
                sid = res['Seat_id']

                # Ticket type = seat type
                ticket_id = DatabaseManager.execute_query(
                    "INSERT INTO Tickets "
                    "(Event_id,Customer_id,Seat_id,Ticket_type,Price,Total_amount,Purchase_date) "
                    "VALUES (%s,%s,%s,%s,%s,%s,NOW())",
                    (eid, cid, sid, stype, price, price))

                if not ticket_id:
                    messagebox.showerror("Error", "Failed to create ticket!", parent=dlg); return

                DatabaseManager.execute_query(
                    "INSERT INTO Payments (Customer_id,Ticket_id,Amount,Status,Payment_date) "
                    "VALUES (%s,%s,%s,'COMPLETED',NOW())",
                    (cid, ticket_id, price))

                DatabaseManager.execute_query(
                    "UPDATE Reservation SET Reservation_status='confirmed' "
                    "WHERE Reservation_id=%s",
                    (res['Reservation_id'],))

                DatabaseManager.execute_query(
                    "UPDATE Seats SET Seat_status='sold' WHERE Seat_id=%s", (sid,))

                messagebox.showinfo(
                    "✅ Payment Successful",
                    f"Ticket #{ticket_id} issued!\n"
                    f"Type: {stype}\n"
                    f"Amount paid: EGP {price:,.0f}\n\n"
                    "Check 'My Tickets' to view your ticket.",
                    parent=dlg)
                dlg.destroy()
                self._load_my_reservations()

            except Exception as pay_err:
                messagebox.showerror("Error", str(pay_err), parent=dlg)

        self._dlg_save_btn(frame, "✅ Confirm Payment", confirm_payment, "#10b981", "#059669")

    # ─────────────────────────────────────────────────────
    #  ADMIN — PAYMENTS
    # ─────────────────────────────────────────────────────
    def show_payments(self):
        self.clear_content()
        self._set_active("Payments")
        hdr = self._page_header("💳 Payments", "All transactions")
        ctk.CTkButton(hdr, text="+ Add Payment", height=34,
                      fg_color="#3b82f6", hover_color="#2563eb", corner_radius=8,
                      command=self._add_payment_dialog).pack(side="right", padx=16)
        self._pay_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._pay_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_payments_admin()

    def _load_payments_admin(self):
        for w in self._pay_box.winfo_children():
            w.destroy()

        def fetch():
            data = DatabaseManager.execute_query("""
                SELECT P.*, C.First_name, C.Last_name, T.Ticket_type, E.Event_name
                FROM Payments P
                JOIN Customers C ON P.Customer_id=C.Customer_id
                JOIN Tickets   T ON P.Ticket_id=T.Ticket_id
                JOIN Events    E ON T.Event_id=E.Event_id
                ORDER BY P.Payment_date DESC
            """, fetch=True)
            self.after(0, lambda: self._render_payments(data or []))

        threading.Thread(target=fetch, daemon=True).start()

    def _render_payments(self, payments):
        box = self._pay_box
        cols = [("Pay #", 70), ("Customer", 155), ("Event", 155),
                ("Type", 90), ("Amount", 110), ("Status", 110), ("Date", 145)]
        self._table_header(box, cols)
        if not payments:
            self._empty_msg(box, "No payments found."); return
        st_colors   = {"COMPLETED": "#10b981", "PENDING": "#f59e0b"}
        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}
        for i, p in enumerate(payments):
            row = self._table_row(box, i)
            self._cell(row, f"#{p['Payment_id']}",                               70)
            self._cell(row, f"{p.get('First_name','')} {p.get('Last_name','')}",155)
            self._cell(row, p.get('Event_name', ''),                             155)
            ttype = str(p.get('Ticket_type', ''))
            frame_t = ctk.CTkFrame(row, fg_color="#1e293b", corner_radius=6, width=84)
            frame_t.pack(side="left", padx=4, pady=6)
            frame_t.pack_propagate(False)
            ctk.CTkLabel(frame_t, text=ttype, font=ctk.CTkFont(size=11),
                         text_color=type_colors.get(ttype, "#cbd5e1")).pack(expand=True)
            self._cell(row, f"EGP {p.get('Amount',0):,.0f}",                    110)
            st = str(p.get('Status', 'PENDING'))
            self._status_badge(row, st, st_colors.get(st, "#64748b"))
            self._cell(row, str(p.get('Payment_date', ''))[:16],                 145)

    def _add_payment_dialog(self):
        dlg, frame = self._dialog("Add Payment", 440, 420)
        customers = DatabaseManager.execute_query(
            "SELECT Customer_id,First_name,Last_name FROM Customers", fetch=True) or []
        tickets   = DatabaseManager.execute_query(
            "SELECT Ticket_id,Ticket_type,Price FROM Tickets", fetch=True) or []
        cu_lbl = [f"{c['First_name']} {c['Last_name']} (#{c['Customer_id']})" for c in customers]
        tk_lbl = [f"#{t['Ticket_id']} [{t['Ticket_type']}] EGP{t['Price']:,.0f}" for t in tickets]
        v_cu   = self._dlg_dropdown(frame, "Customer", cu_lbl or ["No customers"])
        v_tk   = self._dlg_dropdown(frame, "Ticket",   tk_lbl or ["No tickets"])
        v_amt  = self._dlg_field(frame, "Amount (EGP)", "0")
        v_st   = self._dlg_dropdown(frame, "Status", ["COMPLETED", "PENDING"])

        def save():
            if not customers or not tickets:
                messagebox.showwarning("Warning", "Missing data", parent=dlg); return
            try:
                cid = customers[cu_lbl.index(v_cu.get()) if v_cu.get() in cu_lbl else 0]['Customer_id']
                tid = tickets[tk_lbl.index(v_tk.get()) if v_tk.get() in tk_lbl else 0]['Ticket_id']
                DatabaseManager.execute_query(
                    "INSERT INTO Payments (Customer_id,Ticket_id,Amount,Status) VALUES (%s,%s,%s,%s)",
                    (cid, tid, float(v_amt.get() or 0), v_st.get()))
                dlg.destroy()
                self._load_payments_admin()
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=dlg)

        self._dlg_save_btn(frame, "Add Payment", save)

    # ─────────────────────────────────────────────────────
    #  ADMIN — USERS
    # ─────────────────────────────────────────────────────
    def show_users(self):
        self.clear_content()
        self._set_active("Users")
        hdr = self._page_header("👥 Users", "Manage customers")
        ctk.CTkButton(hdr, text="+ Add User", height=34,
                      fg_color="#3b82f6", hover_color="#2563eb", corner_radius=8,
                      command=self._add_user_dialog).pack(side="right", padx=16)
        self._usr_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._usr_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_users()

    def _load_users(self):
        for w in self._usr_box.winfo_children():
            w.destroy()
        threading.Thread(target=lambda: self.after(0, lambda: self._render_users(
            DatabaseManager.execute_query(
                "SELECT Customer_id,First_name,Last_name,User_name,Age,Email,Phone,Created_at "
                "FROM Customers ORDER BY Customer_id DESC", fetch=True) or []
        )), daemon=True).start()

    def _render_users(self, users):
        cols = [("ID", 55), ("Name", 155), ("Username", 110), ("Age", 45),
                ("Email", 190), ("Phone", 130), ("Joined", 105), ("Actions", 60)]
        self._table_header(self._usr_box, cols)
        if not users:
            self._empty_msg(self._usr_box); return
        for i, u in enumerate(users):
            row = self._table_row(self._usr_box, i)
            self._cell(row, f"#{u['Customer_id']}",                              55)
            self._cell(row, f"{u.get('First_name','')} {u.get('Last_name','')}",155)
            self._cell(row, u.get('User_name', ''),                             110)
            self._cell(row, u.get('Age', ''),                                    45)
            self._cell(row, u.get('Email', ''),                                 190)
            self._cell(row, u.get('Phone', ''),                                 130)
            self._cell(row, str(u.get('Created_at', ''))[:10],                  105)
            acts = ctk.CTkFrame(row, fg_color="transparent")
            acts.pack(side="left", padx=4)
            self._action_btn(acts, "🗑", "#991b1b", "#7f1d1d",
                             lambda uid=u['Customer_id']: self._delete_user(uid))

    def _add_user_dialog(self):
        dlg, frame = self._dialog("Add Customer", 440, 560)
        v_fn  = self._dlg_field(frame, "First Name", "Ahmed")
        v_ln  = self._dlg_field(frame, "Last Name",  "Mohamed")
        v_un  = self._dlg_field(frame, "Username",   "ahmed_m")
        v_age = self._dlg_field(frame, "Age",        "18")
        v_em  = self._dlg_field(frame, "Email",      "user@example.com")
        v_ph  = self._dlg_field(frame, "Phone",      "+201XXXXXXXXX")
        v_pw  = self._dlg_field(frame, "Password",   "min 8 chars", show="*")

        def save():
            if not all([v_fn.get(), v_ln.get(), v_un.get(), v_age.get(),
                        v_em.get(), v_ph.get(), v_pw.get()]):
                messagebox.showwarning("Warning", "Fill all fields", parent=dlg); return
            if not v_age.get().isdigit():
                messagebox.showerror("Error", "Invalid age", parent=dlg); return
            if len(v_pw.get()) < 8:
                messagebox.showerror("Error", "Password too short", parent=dlg); return
            hashed = bcrypt.hashpw(v_pw.get().encode(), bcrypt.gensalt()).decode()
            DatabaseManager.execute_query(
                "INSERT INTO Customers (First_name,Last_name,User_name,Age,Email,Phone,Password_hash) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s)",
                (v_fn.get(), v_ln.get(), v_un.get(), int(v_age.get()),
                 v_em.get(), v_ph.get(), hashed))
            dlg.destroy()
            self._load_users()

        self._dlg_save_btn(frame, "Add Customer", save, "#3b82f6", "#2563eb")

    def _delete_user(self, uid):
        if messagebox.askyesno("Confirm", "Delete this customer?"):
            DatabaseManager.execute_query("DELETE FROM Customers WHERE Customer_id=%s", (uid,))
            self._load_users()

    # ─────────────────────────────────────────────────────
    #  ADMIN — REPORTS  (all 8 queries included)
    # ─────────────────────────────────────────────────────
    def show_reports(self):
        self.clear_content()
        self._set_active("Reports")
        self._page_header("📈 Reports & Analytics")

        def fetch():
            conn = DatabaseManager.get_connection()
            if not conn:
                return
            try:
                cur = conn.cursor(dictionary=True)

                # ── KPI cards ────────────────────────────
                cur.execute("SELECT COUNT(*) AS c FROM Events");          evts = cur.fetchone()['c']
                cur.execute("SELECT COUNT(*) AS c FROM Tickets");         tkts = cur.fetchone()['c']
                cur.execute("SELECT COUNT(*) AS c FROM Seats WHERE Seat_status='available'")
                av = cur.fetchone()['c']
                cur.execute("SELECT COALESCE(SUM(Amount),0) AS t FROM Payments WHERE Status='COMPLETED'")
                rev = cur.fetchone()['t']
                cur.execute("SELECT COUNT(*) AS c FROM Customers");       cust = cur.fetchone()['c']
                cur.execute("SELECT COUNT(*) AS c FROM Reservation WHERE Reservation_status='pending'")
                pend = cur.fetchone()['c']

                # ── Q1: Available seats per event ─────────
                cur.execute("""
                    SELECT E.Event_name, S.Seat_id, S.Seat_number, S.Seat_type
                    FROM Events E
                    JOIN Seats S ON S.Event_id=E.Event_id
                    WHERE S.Seat_status='available'
                    ORDER BY E.Event_name, S.Seat_type, S.Seat_number
                """)
                avail_seats = cur.fetchall()

                # ── Q2: Customers who booked tickets with event names ──
                cur.execute("""
                    SELECT C.User_name, E.Event_name
                    FROM Tickets T
                    JOIN Customers C ON T.Customer_id=C.Customer_id
                    JOIN Events E    ON T.Event_id=E.Event_id
                    ORDER BY C.User_name
                """)
                cust_booked = cur.fetchall()

                # ── Q3: Tickets sold per event ────────────
                cur.execute("""
                    SELECT E.Event_name, COUNT(T.Ticket_id) AS ticket_sold
                    FROM Events E
                    JOIN Tickets T ON T.Event_id=E.Event_id
                    GROUP BY E.Event_id, E.Event_name
                    ORDER BY ticket_sold DESC
                """)
                sold_per_event = cur.fetchall()

                # ── Q4: Events > 500 tickets sold ─────────
                cur.execute("""
                    SELECT E.Event_name, COUNT(T.Ticket_id) AS ticket_sold
                    FROM Events E
                    JOIN Tickets T ON E.Event_id=T.Event_id
                    GROUP BY E.Event_id, E.Event_name
                    HAVING COUNT(T.Ticket_id) > 500
                    ORDER BY ticket_sold DESC
                """)
                high_demand = cur.fetchall()

                # ── Q5: Confirmed reservations with customer & event ──
                cur.execute("""
                    SELECT C.User_name, E.Event_name, E.Event_date,
                           E.venue, E.Category, E.Price
                    FROM Reservation R
                    JOIN Customers C ON R.Customer_id=C.Customer_id
                    JOIN Events E    ON R.Event_id=E.Event_id
                    WHERE R.Reservation_status='confirmed'
                    ORDER BY E.Event_date
                """)
                confirmed_res = cur.fetchall()

                # ── Q6: Tickets for events in next 30 days ─
                cur.execute("""
                    SELECT T.Ticket_id, E.Event_name, E.Event_date,
                           C.First_name, C.Last_name, C.Email,
                           S.Seat_number, S.Seat_type,
                           T.Ticket_type, T.Price, T.Total_amount
                    FROM Tickets T
                    JOIN Events E    ON T.Event_id=E.Event_id
                    JOIN Customers C ON T.Customer_id=C.Customer_id
                    JOIN Seats S     ON T.Seat_id=S.Seat_id
                    WHERE DATEDIFF(E.Event_date, CURDATE()) BETWEEN 0 AND 30
                    ORDER BY E.Event_date
                """)
                next30 = cur.fetchall()

                # ── Q7: Events with > 100 available seats ──
                cur.execute("""
                    SELECT E.Event_name, COUNT(S.Seat_id) AS avl_seat
                    FROM Events E
                    JOIN Seats S ON S.Event_id=E.Event_id
                    WHERE S.Seat_status='available'
                    GROUP BY E.Event_id, E.Event_name
                    HAVING COUNT(S.Seat_id) > 100
                    ORDER BY avl_seat DESC
                """)
                wide_avl = cur.fetchall()

                # ── Q8: Customers with > 3 tickets ─────────
                cur.execute("""
                    SELECT C.User_name, COUNT(T.Ticket_id) AS sold
                    FROM Tickets T
                    JOIN Customers C ON T.Customer_id=C.Customer_id
                    GROUP BY C.User_name, C.Customer_id
                    HAVING COUNT(T.Ticket_id) > 3
                    ORDER BY sold DESC
                """)
                heavy_buyers = cur.fetchall()

                # ── Q9: Customers who never booked ─────────
                cur.execute("""
                    SELECT C.User_name
                    FROM Customers C
                    LEFT JOIN Tickets T ON C.Customer_id=T.Customer_id
                    WHERE T.Ticket_id IS NULL
                """)
                no_tickets = cur.fetchall()

                # ── Q10: Events above average reservations ──
                cur.execute("""
                    SELECT E.Event_name, COUNT(R.Reservation_id) AS total_res
                    FROM Events E
                    JOIN Reservation R ON R.Event_id=E.Event_id
                    GROUP BY E.Event_id, E.Event_name
                    HAVING COUNT(R.Reservation_id) > (
                        SELECT AVG(res_count) FROM (
                            SELECT COUNT(*) AS res_count FROM Reservation GROUP BY Event_id
                        ) AS sub
                    )
                    ORDER BY total_res DESC
                """)
                above_avg = cur.fetchall()

                # ── Q11: Seat type classification ──────────
                cur.execute("""
                    SELECT
                        CASE
                            WHEN Seat_type = 'Premium'  THEN 'Premium'
                            WHEN Seat_type = 'Standard' THEN 'Standard'
                            WHEN Seat_type = 'Economy'  THEN 'Economy'
                            ELSE 'Other'
                        END AS Classification,
                        COUNT(*) AS seat_count,
                        SUM(CASE WHEN Seat_status='available' THEN 1 ELSE 0 END) AS available,
                        SUM(CASE WHEN Seat_status='sold'      THEN 1 ELSE 0 END) AS sold,
                        SUM(CASE WHEN Seat_status='reserved'  THEN 1 ELSE 0 END) AS reserved
                    FROM Seats
                    GROUP BY Classification
                    ORDER BY FIELD(Classification,'Premium','Standard','Economy','Other')
                """)
                seat_class = cur.fetchall()

                # ── Ticket type revenue ─────────────────────
                cur.execute("""
                    SELECT T.Ticket_type, COUNT(*) AS cnt,
                           COALESCE(SUM(P.Amount),0) AS total
                    FROM Tickets T
                    LEFT JOIN Payments P ON T.Ticket_id=P.Ticket_id AND P.Status='COMPLETED'
                    GROUP BY T.Ticket_type
                """)
                by_type = cur.fetchall()

                self.after(0, lambda: self._render_reports(
                    evts, tkts, av, rev, cust, pend,
                    avail_seats, cust_booked, sold_per_event, high_demand,
                    confirmed_res, next30, wide_avl, heavy_buyers,
                    no_tickets, above_avg, seat_class, by_type))

            except Exception as err:
                msg = str(err)
                logger.error(f"Reports: {msg}")
                self.after(0, lambda: messagebox.showerror("Error", msg))
            finally:
                conn.close()

        threading.Thread(target=fetch, daemon=True).start()

    def _render_reports(self, evts, tkts, av, rev, cust, pend,
                        avail_seats, cust_booked, sold_per_event, high_demand,
                        confirmed_res, next30, wide_avl, heavy_buyers,
                        no_tickets, above_avg, seat_class, by_type):

        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}
        bar_colors  = ["#f59e0b", "#3b82f6", "#10b981", "#ef4444", "#8b5cf6", "#06b6d4"]

        # ── KPI row ───────────────────────────────────────
        row = ctk.CTkFrame(self.content, fg_color="transparent")
        row.pack(fill="x", padx=18, pady=8)
        self._stat_card(row, "Total Events",    evts,          "🎪", "#3b82f6")
        self._stat_card(row, "Tickets Issued",  tkts,          "🎫", "#10b981")
        self._stat_card(row, "Seats Available", av,            "💺", "#f59e0b")
        self._stat_card(row, "Revenue (EGP)",   f"{rev:,.0f}", "💰", "#ef4444")
        self._stat_card(row, "Customers",       cust,          "👥", "#8b5cf6")
        self._stat_card(row, "Pending Res.",    pend,          "📋", "#06b6d4")

        def _section(title, subtitle=""):
            card = ctk.CTkFrame(self.content, fg_color="#1e293b", corner_radius=14)
            card.pack(fill="x", padx=24, pady=8)
            head = ctk.CTkFrame(card, fg_color="transparent")
            head.pack(fill="x", padx=18, pady=(14, 6))
            ctk.CTkLabel(head, text=title,
                         font=ctk.CTkFont(size=14, weight="bold"), text_color="white").pack(side="left")
            if subtitle:
                ctk.CTkLabel(head, text=subtitle,
                             font=ctk.CTkFont(size=11), text_color="#64748b").pack(side="left", padx=8)
            return card

        # ── Q11: Seat type classification ─────────────────
        sc = _section("💺 Seat Classification", "Premium / Standard / Economy")
        t_row = ctk.CTkFrame(sc, fg_color="transparent")
        t_row.pack(fill="x", padx=18, pady=(0, 14))
        for s in seat_class:
            clr   = type_colors.get(s['Classification'], "#8b5cf6")
            c_card = ctk.CTkFrame(t_row, fg_color="#0f172a", corner_radius=12)
            c_card.pack(side="left", padx=6, expand=True, fill="both")
            ctk.CTkLabel(c_card, text=s['Classification'],
                         font=ctk.CTkFont(size=14, weight="bold"), text_color=clr).pack(padx=14, pady=(12, 4))
            ctk.CTkLabel(c_card, text=f"Total: {s['seat_count']}",
                         font=ctk.CTkFont(size=13, weight="bold"), text_color="white").pack(padx=14)
            ctk.CTkLabel(c_card, text=f"Available: {s['available']}",
                         font=ctk.CTkFont(size=11), text_color="#10b981").pack(padx=14)
            ctk.CTkLabel(c_card, text=f"Sold: {s['sold']}",
                         font=ctk.CTkFont(size=11), text_color="#ef4444").pack(padx=14)
            ctk.CTkLabel(c_card, text=f"Reserved: {s['reserved']}",
                         font=ctk.CTkFont(size=11), text_color="#f59e0b").pack(padx=14, pady=(0, 12))

        # ── Revenue by ticket type ────────────────────────
        rev_c = _section("💰 Revenue by Ticket Type")
        t2_row = ctk.CTkFrame(rev_c, fg_color="transparent")
        t2_row.pack(fill="x", padx=18, pady=(0, 14))
        for i, t in enumerate(by_type):
            clr   = type_colors.get(str(t.get('Ticket_type','')), bar_colors[i % len(bar_colors)])
            c_card = ctk.CTkFrame(t2_row, fg_color="#0f172a", corner_radius=12)
            c_card.pack(side="left", padx=6)
            ctk.CTkLabel(c_card, text=str(t.get('Ticket_type','—')),
                         font=ctk.CTkFont(size=13, weight="bold"), text_color=clr).pack(padx=16, pady=(12, 4))
            ctk.CTkLabel(c_card, text=f"EGP {t['total']:,.0f}",
                         font=ctk.CTkFont(size=15, weight="bold"), text_color="white").pack(padx=16)
            ctk.CTkLabel(c_card, text=f"{t['cnt']} tickets",
                         font=ctk.CTkFont(size=11), text_color="#64748b").pack(padx=16, pady=(0, 12))

        # ── Q3: Tickets sold per event ────────────────────
        q3 = _section("🎫 Q3 — Tickets Sold per Event")
        if sold_per_event:
            self._table_header(q3, [("Event", 280), ("Tickets Sold", 130)])
            max_s = max(r['ticket_sold'] for r in sold_per_event) or 1
            for i, r in enumerate(sold_per_event):
                rw = self._table_row(q3, i)
                self._cell(rw, r['Event_name'], 280)
                self._cell(rw, str(r['ticket_sold']), 130)
        else:
            self._empty_msg(q3, "No tickets sold yet.")
        ctk.CTkFrame(q3, fg_color="transparent", height=8).pack()

        # ── Q4: High demand events > 500 ─────────────────
        q4 = _section("🔥 Q4 — High Demand Events", "> 500 tickets sold")
        if high_demand:
            self._table_header(q4, [("Event", 280), ("Tickets Sold", 130)])
            for i, r in enumerate(high_demand):
                rw = self._table_row(q4, i)
                self._cell(rw, r['Event_name'],       280)
                self._cell(rw, str(r['ticket_sold']), 130)
        else:
            self._empty_msg(q4, "No events with > 500 tickets yet.")
        ctk.CTkFrame(q4, fg_color="transparent", height=8).pack()

        # ── Q2: Customers who booked with event names ─────
        q2 = _section("👥 Q2 — Customers with Booked Tickets")
        if cust_booked:
            self._table_header(q2, [("Username", 180), ("Event", 280)])
            for i, r in enumerate(cust_booked):
                rw = self._table_row(q2, i)
                self._cell(rw, r.get('User_name',''), 180)
                self._cell(rw, r.get('Event_name',''), 280)
        else:
            self._empty_msg(q2, "No bookings yet.")
        ctk.CTkFrame(q2, fg_color="transparent", height=8).pack()

        # ── Q5: Confirmed reservations ────────────────────
        q5 = _section("✅ Q5 — Confirmed Reservations")
        if confirmed_res:
            self._table_header(q5, [("Username", 140), ("Event", 180), ("Date", 100),
                                     ("Venue", 140), ("Price", 90)])
            for i, r in enumerate(confirmed_res):
                rw = self._table_row(q5, i)
                self._cell(rw, r.get('User_name',''),              140)
                self._cell(rw, r.get('Event_name',''),             180)
                self._cell(rw, str(r.get('Event_date',''))[:10],   100)
                self._cell(rw, r.get('venue',''),                  140)
                self._cell(rw, f"EGP {r.get('Price',0):,.0f}",     90)
        else:
            self._empty_msg(q5, "No confirmed reservations.")
        ctk.CTkFrame(q5, fg_color="transparent", height=8).pack()

        # ── Q6: Tickets for events in next 30 days ────────
        q6 = _section("📅 Q6 — Tickets: Events in Next 30 Days")
        if next30:
            self._table_header(q6, [("Ticket#", 65), ("Event", 160), ("Date", 95),
                                     ("Customer", 130), ("Seat", 60), ("Type", 85), ("Price", 80)])
            for i, r in enumerate(next30):
                rw = self._table_row(q6, i)
                self._cell(rw, f"#{r['Ticket_id']}",                       65)
                self._cell(rw, r.get('Event_name',''),                     160)
                self._cell(rw, str(r.get('Event_date',''))[:10],            95)
                self._cell(rw, f"{r.get('First_name','')} {r.get('Last_name','')}", 130)
                self._cell(rw, r.get('Seat_number',''),                     60)
                ttype = str(r.get('Ticket_type',''))
                frame_t = ctk.CTkFrame(rw, fg_color="#1e293b", corner_radius=6, width=80)
                frame_t.pack(side="left", padx=3, pady=5)
                frame_t.pack_propagate(False)
                ctk.CTkLabel(frame_t, text=ttype, font=ctk.CTkFont(size=10),
                             text_color=type_colors.get(ttype,"#cbd5e1")).pack(expand=True)
                self._cell(rw, f"EGP {r.get('Price',0):,.0f}", 80)
        else:
            self._empty_msg(q6, "No tickets for events in the next 30 days.")
        ctk.CTkFrame(q6, fg_color="transparent", height=8).pack()

        # ── Q7: Events with > 100 available seats ─────────
        q7 = _section("💺 Q7 — Events with > 100 Available Seats")
        if wide_avl:
            self._table_header(q7, [("Event", 300), ("Available Seats", 130)])
            for i, r in enumerate(wide_avl):
                rw = self._table_row(q7, i)
                self._cell(rw, r['Event_name'],       300)
                self._cell(rw, str(r['avl_seat']),    130)
        else:
            self._empty_msg(q7, "No events with > 100 available seats.")
        ctk.CTkFrame(q7, fg_color="transparent", height=8).pack()

        # ── Q8: Customers with > 3 tickets ────────────────
        q8 = _section("🏆 Q8 — Customers with More than 3 Tickets")
        if heavy_buyers:
            self._table_header(q8, [("Username", 220), ("Tickets Bought", 130)])
            for i, r in enumerate(heavy_buyers):
                rw = self._table_row(q8, i)
                self._cell(rw, r['User_name'], 220)
                self._cell(rw, str(r['sold']), 130)
        else:
            self._empty_msg(q8, "No customers with > 3 tickets.")
        ctk.CTkFrame(q8, fg_color="transparent", height=8).pack()

        # ── Q9: Customers who never booked ────────────────
        q9 = _section("🚫 Q9 — Customers Who Never Booked a Ticket")
        if no_tickets:
            self._table_header(q9, [("Username", 280)])
            for i, r in enumerate(no_tickets):
                rw = self._table_row(q9, i)
                self._cell(rw, r['User_name'], 280)
        else:
            self._empty_msg(q9, "All customers have booked at least one ticket.")
        ctk.CTkFrame(q9, fg_color="transparent", height=8).pack()

        # ── Q10: Events above average reservations ─────────
        q10 = _section("📊 Q10 — Events Above Average Reservations")
        if above_avg:
            self._table_header(q10, [("Event", 280), ("Reservations", 130)])
            for i, r in enumerate(above_avg):
                rw = self._table_row(q10, i)
                self._cell(rw, r['Event_name'],      280)
                self._cell(rw, str(r['total_res']),  130)
        else:
            self._empty_msg(q10, "Not enough data to calculate averages.")
        ctk.CTkFrame(q10, fg_color="transparent", height=8).pack()

        # ── Q1: Available seats (summary by event) ─────────
        q1 = _section("🪑 Q1 — Available Seats per Event")
        if avail_seats:
            # Group by event for display
            event_counts = {}
            for s in avail_seats:
                en = s['Event_name']
                if en not in event_counts:
                    event_counts[en] = {"Premium": 0, "Standard": 0, "Economy": 0}
                t = s.get('Seat_type', 'Economy')
                if t in event_counts[en]:
                    event_counts[en][t] += 1
            self._table_header(q1, [("Event", 200), ("Premium", 90), ("Standard", 90), ("Economy", 90)])
            for i, (en, counts) in enumerate(event_counts.items()):
                rw = self._table_row(q1, i)
                self._cell(rw, en,                         200)
                ctk.CTkLabel(rw, text=str(counts['Premium']),
                             font=ctk.CTkFont(size=12), text_color="#f59e0b",
                             width=90, anchor="w").pack(side="left", padx=8, pady=8)
                ctk.CTkLabel(rw, text=str(counts['Standard']),
                             font=ctk.CTkFont(size=12), text_color="#3b82f6",
                             width=90, anchor="w").pack(side="left", padx=8, pady=8)
                ctk.CTkLabel(rw, text=str(counts['Economy']),
                             font=ctk.CTkFont(size=12), text_color="#10b981",
                             width=90, anchor="w").pack(side="left", padx=8, pady=8)
        else:
            self._empty_msg(q1, "No available seats.")
        ctk.CTkFrame(q1, fg_color="transparent", height=8).pack()

    # ─────────────────────────────────────────────────────
    #  USER — BROWSE EVENTS
    # ─────────────────────────────────────────────────────
    def show_browse_events(self):
        self.clear_content()
        self._set_active("Browse Events")
        self._page_header("🎪 Browse Events", "Find and reserve your seat")
        self._browse_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._browse_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_browse_events()

    def _load_browse_events(self):
        for w in self._browse_box.winfo_children():
            w.destroy()
        threading.Thread(target=lambda: self.after(0, lambda: self._render_browse_events(
            DatabaseManager.execute_query(
                "SELECT * FROM Events WHERE Event_date >= CURDATE() ORDER BY Event_date ASC",
                fetch=True) or []
        )), daemon=True).start()

    def _render_browse_events(self, events):
        cols = [("Event Name", 190), ("Date", 100), ("Venue", 140),
                ("Category", 100), ("Base Price", 90), ("Action", 90)]
        self._table_header(self._browse_box, cols)
        if not events:
            self._empty_msg(self._browse_box, "No upcoming events found."); return
        for i, ev in enumerate(events):
            row = self._table_row(self._browse_box, i)
            self._cell(row, ev.get('Event_name', ''),          190)
            self._cell(row, str(ev.get('Event_date',''))[:10], 100)
            self._cell(row, ev.get('venue', ''),               140)
            self._cell(row, ev.get('Category', ''),            100)
            self._cell(row, f"EGP {float(ev.get('Price') or 0):,.0f}", 90)
            acts = ctk.CTkFrame(row, fg_color="transparent")
            acts.pack(side="left", padx=4)
            ctk.CTkButton(acts, text="Book", width=60, height=28, corner_radius=6,
                          fg_color="#8b5cf6", hover_color="#7c3aed",
                          command=lambda e=ev: self._book_event_dialog(e)).pack()

    def _book_event_dialog(self, ev):
        """Show available seats grouped by type with their prices."""
        seats = DatabaseManager.execute_query(
            "SELECT Seat_id, Seat_number, Seat_type FROM Seats "
            "WHERE Event_id=%s AND Seat_status='available' "
            "ORDER BY Seat_type, Seat_number",
            (ev['Event_id'],), fetch=True) or []

        se_lbl = [
            f"[{s['Seat_type']}] {s['Seat_number']} — #{s['Seat_id']}"
            for s in seats
        ]

        base_price = float(ev.get('Price') or 0)
        type_colors = {"Premium": "#f59e0b", "Standard": "#3b82f6", "Economy": "#10b981"}

        dlg, frame = self._dialog(f"Reserve: {ev['Event_name']}", 460, 460)
        ctk.CTkLabel(frame, text=f"Event:   {ev['Event_name']}",
                     font=ctk.CTkFont(size=13, weight="bold"), text_color="#60a5fa").pack(
            anchor="w", pady=(0, 4))
        ctk.CTkLabel(frame,
                     text=f"Date:    {str(ev.get('Event_date',''))[:10]}  |  {ev.get('venue','')}",
                     font=ctk.CTkFont(size=12), text_color="#94a3b8").pack(anchor="w", pady=(0, 6))

        # Seat type price legend
        legend = ctk.CTkFrame(frame, fg_color="#0f172a", corner_radius=8)
        legend.pack(fill="x", pady=(0, 10))
        for stype, clr in type_colors.items():
            ctk.CTkLabel(legend, text=f"  {stype}: EGP {base_price:,.0f}  ",
                         font=ctk.CTkFont(size=11), text_color=clr).pack(side="left", padx=4, pady=6)

        v_seat = self._dlg_dropdown(frame, "Choose Seat", se_lbl or ["No seats available"])

        def save():
            if not seats:
                messagebox.showwarning("Warning", "No available seats", parent=dlg); return
            try:
                cid   = self.user_info['data']['Customer_id']
                label = v_seat.get()
                if label not in se_lbl:
                    messagebox.showerror("Error", "Invalid seat selection", parent=dlg); return
                sidx  = se_lbl.index(label)
                sid   = seats[sidx]['Seat_id']
                stype = seats[sidx]['Seat_type']

                DatabaseManager.execute_query(
                    "UPDATE Seats SET Seat_status='reserved' "
                    "WHERE Seat_id=%s AND Seat_status='available'", (sid,))

                DatabaseManager.execute_query(
                    "INSERT INTO Reservation "
                    "(Event_id,Customer_id,Seat_id,Seat_count,Reservation_status) "
                    "VALUES (%s,%s,%s,1,'pending')",
                    (ev['Event_id'], cid, sid))

                messagebox.showinfo(
                    "✅ Reserved",
                    f"Seat {seats[sidx]['Seat_number']} [{stype}] reserved!\n"
                    "Go to 'My Reservations' and press 💳 Pay to confirm.",
                    parent=dlg)
                dlg.destroy()
            except Exception as e:
                messagebox.showerror("Error", str(e), parent=dlg)

        self._dlg_save_btn(frame, "Confirm Reservation", save, "#8b5cf6", "#7c3aed")

    # ─────────────────────────────────────────────────────
    #  USER — MY RESERVATIONS
    # ─────────────────────────────────────────────────────
    def show_my_reservations(self):
        self.clear_content()
        self._set_active("My Reservations")
        self._page_header("📋 My Reservations", "Pending → press 💳 Pay to confirm")
        self._my_res_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._my_res_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_my_reservations()

    def _load_my_reservations(self):
        for w in self._my_res_box.winfo_children():
            w.destroy()

        def fetch():
            cid  = self.user_info['data']['Customer_id']
            data = DatabaseManager.execute_query("""
                SELECT R.*, E.Event_name, S.Seat_number, S.Seat_type,
                       C.First_name, C.Last_name
                FROM Reservation R
                JOIN Events    E ON R.Event_id=E.Event_id
                JOIN Seats     S ON R.Seat_id=S.Seat_id
                JOIN Customers C ON R.Customer_id=C.Customer_id
                WHERE R.Customer_id=%s
                ORDER BY R.Reservation_date DESC
            """, (cid,), fetch=True)
            self.after(0, lambda: self._render_reservations(data or [], admin=False))

        threading.Thread(target=fetch, daemon=True).start()

    # ─────────────────────────────────────────────────────
    #  USER — MY TICKETS
    # ─────────────────────────────────────────────────────
    def show_my_tickets(self):
        self.clear_content()
        self._set_active("My Tickets")
        self._page_header("🎫 My Tickets", "Your purchased tickets")
        self._my_tkt_box = ctk.CTkFrame(self.content, fg_color="transparent")
        self._my_tkt_box.pack(fill="both", expand=True, padx=24, pady=8)
        self._load_my_tickets()

    def _load_my_tickets(self):
        for w in self._my_tkt_box.winfo_children():
            w.destroy()

        def fetch():
            cid  = self.user_info['data']['Customer_id']
            data = DatabaseManager.execute_query("""
                SELECT T.*, E.Event_name, C.First_name, C.Last_name,
                       S.Seat_number, S.Seat_type
                FROM Tickets T
                JOIN Events    E ON T.Event_id=E.Event_id
                JOIN Customers C ON T.Customer_id=C.Customer_id
                JOIN Seats     S ON T.Seat_id=S.Seat_id
                WHERE T.Customer_id=%s
                ORDER BY T.Ticket_id DESC
            """, (cid,), fetch=True)
            self.after(0, lambda: self._render_tickets(data or [], admin=False))

        threading.Thread(target=fetch, daemon=True).start()


# ─────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    logger.info("Starting TicketsPro System...")
    AuthScreen().mainloop()
    logger.info("App closed")