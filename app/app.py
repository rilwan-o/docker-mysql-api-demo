import os
import time
from flask import Flask, request, jsonify
import mysql.connector
from mysql.connector import Error

app = Flask(__name__)

# --- Read configuration from environment variables (set in .env / docker-compose) ---
DB_HOST = os.environ.get("DB_HOST", "db")
DB_PORT = int(os.environ.get("DB_PORT", "3306"))
DB_USER = os.environ.get("DB_USER", "demo_user")
DB_PASSWORD = os.environ.get("DB_PASSWORD", "demo_pass")
DB_NAME = os.environ.get("DB_NAME", "demo_db")
APP_PORT = int(os.environ.get("APP_PORT", "5000"))

def create_connection():
    """Create a new DB connection using env vars."""
    return mysql.connector.connect(
        host=DB_HOST, port=DB_PORT, user=DB_USER, password=DB_PASSWORD, database=DB_NAME
    )

def wait_for_db(max_attempts=30, delay_seconds=2):
    """Retry until the DB accepts connections (simple, beginner-friendly wait)."""        
    for attempt in range(1, max_attempts + 1):
        try:
            conn = create_connection()
            conn.close()
            print("✅ Database is reachable.")
            return True
        except Error as e:
            print(f"DB not ready (attempt {attempt}/{max_attempts}): {e}")
            time.sleep(delay_seconds)
            print("❌ Could not connect to the database. Check your settings.")
            return False

@app.route("/health", methods=["GET"])
def health():
    """Basic health endpoint to check the API and DB status."""        
    try:
        conn = create_connection()
        cur = conn.cursor()
        cur.execute("SELECT 1")
        cur.fetchone()
        cur.close()
        conn.close()
        db_status = "up"
    except Error:
        db_status = "down"
    return jsonify(status="ok", db=db_status)

@app.route("/users", methods=["GET"])
def list_users():
    """Return all users from the DB."""        
    conn = create_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT id, name, created_at FROM users ORDER BY id")
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify(rows)

@app.route("/users", methods=["POST"])
def create_user():
    """Create a new user by name."""        
    data = request.get_json(silent=True) or {}
    name = data.get("name")
    if not name or not isinstance(name, str):
        return jsonify(error="name is required (string)"), 400

    conn = create_connection()
    cur = conn.cursor()
    cur.execute("INSERT INTO users (name) VALUES (%s)", (name,))
    conn.commit()
    new_id = cur.lastrowid
    cur.close()
    conn.close()
    return jsonify(id=new_id, name=name), 201

if __name__ == "__main__":
    # Wait a bit for the DB to be ready on startup (compose starts both together)
    wait_for_db()
    app.run(host="0.0.0.0", port=APP_PORT)
