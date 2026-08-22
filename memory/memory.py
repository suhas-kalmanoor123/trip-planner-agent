import sqlite3
import json


# ==========================================
# DATABASE FILE
# ==========================================

DATABASE = "memory.db"


# ==========================================
# CONNECT TO DATABASE
# ==========================================

def get_connection():

    connection = sqlite3.connect(DATABASE)

    return connection


# ==========================================
# CREATE DATABASE TABLES
# ==========================================

def setup_database():

    connection = get_connection()

    cursor = connection.cursor()

    # --------------------------------------
    # USER PREFERENCES
    # --------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS preferences (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id TEXT NOT NULL,

            key TEXT NOT NULL,

            value TEXT NOT NULL,

            UNIQUE(user_id, key)
        )
    """)

    # --------------------------------------
    # PREVIOUS DAY PLANS
    # --------------------------------------

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS day_plans (

            id INTEGER PRIMARY KEY AUTOINCREMENT,

            user_id TEXT NOT NULL,

            day_number INTEGER NOT NULL,

            plan TEXT NOT NULL
        )
    """)

    connection.commit()

    connection.close()


# ==========================================
# SAVE USER PREFERENCE
# ==========================================

def save_preference(user_id: str, key: str, value) -> None:

    connection = get_connection()

    cursor = connection.cursor()

    # Convert Python data into text
    # so SQLite can store it.

    if isinstance(value, (dict, list)):

        value = json.dumps(value)

    else:

        value = str(value)

    cursor.execute("""
        INSERT INTO preferences
        (user_id, key, value)

        VALUES (?, ?, ?)

        ON CONFLICT(user_id, key)

        DO UPDATE SET
            value = excluded.value
    """, (
        user_id,
        key,
        value
    ))

    connection.commit()

    connection.close()


# ==========================================
# GET USER MEMORY
# ==========================================

def get_context(user_id: str) -> dict:

    connection = get_connection()

    cursor = connection.cursor()

    # --------------------------------------
    # GET PREFERENCES
    # --------------------------------------

    cursor.execute("""
        SELECT key, value

        FROM preferences

        WHERE user_id = ?
    """, (user_id,))

    preference_rows = cursor.fetchall()

    preferences = {}

    for key, value in preference_rows:

        try:

            value = json.loads(value)

        except:

            pass

        preferences[key] = value


    # --------------------------------------
    # GET PREVIOUS DAY PLANS
    # --------------------------------------

    cursor.execute("""
        SELECT day_number, plan

        FROM day_plans

        WHERE user_id = ?

        ORDER BY day_number
    """, (user_id,))

    plan_rows = cursor.fetchall()

    previous_day_plans = []

    for day_number, plan in plan_rows:

        try:

            plan = json.loads(plan)

        except:

            pass

        previous_day_plans.append({

            "day_number": day_number,

            "plan": plan

        })


    connection.close()


    # --------------------------------------
    # RETURN MEMORY
    # --------------------------------------

    return {

        "preferences": preferences,

        "previous_day_plans": previous_day_plans

    }


# ==========================================
# SAVE A DAY PLAN
# ==========================================

def log_day_plan(
    user_id: str,
    day_number: int,
    day: dict
) -> None:

    # --------------------------------------
    # Check that the Day object has the
    # structure expected by models.py
    # --------------------------------------

    if not isinstance(day, dict):

        raise TypeError(
            "day must be a dictionary"
        )


    # --------------------------------------
    # Check day_number
    # --------------------------------------

    if "day_number" not in day:

        day["day_number"] = day_number


    # --------------------------------------
    # Convert Day dictionary to JSON
    # --------------------------------------

    plan = json.dumps(day)


    # --------------------------------------
    # Save to SQLite
    # --------------------------------------

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO day_plans
        (user_id, day_number, plan)

        VALUES (?, ?, ?)
    """, (
        user_id,
        day_number,
        plan
    ))

    connection.commit()

    connection.close()


# ==========================================
# CREATE DATABASE WHEN FILE STARTS
# ==========================================

setup_database()