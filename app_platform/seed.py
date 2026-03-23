"""
Seeds the database with a demo admin account on first run.
Admin credentials are loaded from .env (ADMIN_EMAIL / ADMIN_PASSWORD).
Fallback: admin@demo.com / admin123
"""
import os
from dotenv import load_dotenv
from database.db_connection import init_db, get_conn
from app_platform.auth.register import register_user
from app_platform.notifications.notification_service import send_notification

load_dotenv()

ADMIN_EMAIL = os.getenv("ADMIN_EMAIL", "admin@demo.com")
ADMIN_PASSWORD = os.getenv("ADMIN_PASSWORD", "admin123")


def seed():
    init_db()
    conn = get_conn()
    existing = conn.execute("SELECT id FROM users WHERE email=?", (ADMIN_EMAIL,)).fetchone()
    if not existing:
        token, user = register_user("Admin User", ADMIN_EMAIL, ADMIN_PASSWORD, role="admin")
        if token:
            send_notification(user["id"], "Welcome to AI Data Analyst Platform! 🎉", "success")
            send_notification(user["id"], "Your admin account is ready. Explore the Admin Dashboard.", "info")
            print(f"✅ Demo admin created: {ADMIN_EMAIL}")
        else:
            print(f"⚠️ Seed failed: {user}")
    # Only update role if it's wrong — avoids unnecessary write on every boot
    else:
        row = conn.execute("SELECT role FROM users WHERE email=?", (ADMIN_EMAIL,)).fetchone()
        if row and row["role"] != "admin":
            conn.execute("UPDATE users SET role='admin' WHERE email=?", (ADMIN_EMAIL,))
            conn.commit()
        print("✅ DB already seeded.")


if __name__ == "__main__":
    seed()
