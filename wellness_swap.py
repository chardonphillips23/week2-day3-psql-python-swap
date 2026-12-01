import os
import psycopg

DB_HOST = os.getenv("PGHOST", "localhost")
DB_PORT = os.getenv("PGPORT", "5432")
DB_USER = os.getenv("PGUSER", os.getenv("USER", "postgres"))
DB_PASSWORD = os.getenv("PGPASSWORD", "")

DB_DAILY = "wellness_daily"
DB_HABITS = "wellness_habits"


def get_connection(dbname="postgres"):
    return psycopg.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        dbname=dbname,
    )


def create_databases():
    with get_connection("postgres") as conn:
        conn.autocommit = True
        with conn.cursor() as cur:
            for db_name in (DB_DAILY, DB_HABITS):
                cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (db_name,))
                if not cur.fetchone():
                    cur.execute(f'CREATE DATABASE "{db_name}"')


def setup_tables():
    with get_connection(DB_DAILY) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    goal TEXT NOT NULL
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS check_ins (
                    id SERIAL PRIMARY KEY,
                    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                    mood_score INTEGER NOT NULL,
                    notes TEXT
                )
            """)
        conn.commit()

    with get_connection(DB_HABITS) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                CREATE TABLE IF NOT EXISTS habits (
                    id SERIAL PRIMARY KEY,
                    name TEXT NOT NULL,
                    category TEXT NOT NULL
                )
            """)
            cur.execute("""
                CREATE TABLE IF NOT EXISTS habit_logs (
                    id SERIAL PRIMARY KEY,
                    habit_id INTEGER NOT NULL REFERENCES habits(id) ON DELETE CASCADE,
                    completed BOOLEAN NOT NULL DEFAULT FALSE,
                    log_date DATE NOT NULL DEFAULT CURRENT_DATE
                )
            """)
        conn.commit()


def add_user(name, goal):
    with get_connection(DB_DAILY) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (name, goal) VALUES (%s, %s) RETURNING id",
                (name, goal),
            )
            user_id = cur.fetchone()[0]
        conn.commit()
    return user_id


def get_users():
    with get_connection(DB_DAILY) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, goal FROM users ORDER BY id")
            return cur.fetchall()


def add_check_in(user_id, mood_score, notes=""):
    with get_connection(DB_DAILY) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO check_ins (user_id, mood_score, notes) VALUES (%s, %s, %s) RETURNING id",
                (user_id, mood_score, notes),
            )
            check_in_id = cur.fetchone()[0]
        conn.commit()
    return check_in_id


def update_check_in_mood(check_in_id, mood_score):
    with get_connection(DB_DAILY) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE check_ins SET mood_score = %s WHERE id = %s",
                (mood_score, check_in_id),
            )
        conn.commit()


def delete_check_in(check_in_id):
    with get_connection(DB_DAILY) as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM check_ins WHERE id = %s", (check_in_id,))
        conn.commit()


def add_habit(name, category):
    with get_connection(DB_HABITS) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO habits (name, category) VALUES (%s, %s) RETURNING id",
                (name, category),
            )
            habit_id = cur.fetchone()[0]
        conn.commit()
    return habit_id


def get_habits():
    with get_connection(DB_HABITS) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id, name, category FROM habits ORDER BY id")
            return cur.fetchall()


def update_habit_name(habit_id, new_name):
    with get_connection(DB_HABITS) as conn:
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE habits SET name = %s WHERE id = %s",
                (new_name, habit_id),
            )
        conn.commit()


def delete_habit(habit_id):
    with get_connection(DB_HABITS) as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM habits WHERE id = %s", (habit_id,))
        conn.commit()


if __name__ == "__main__":
    create_databases()
    setup_tables()

    uid = add_user("Jordan", "Consistent daily check-ins")
    cid = add_check_in(uid, 7, "Steady morning start")
    update_check_in_mood(cid, 9)
    print("Users:", get_users())
    delete_check_in(cid)

    hid = add_habit("Gym Conditioning", "Fitness")
    update_habit_name(hid, "Strength & Conditioning")
    print("Habits:", get_habits())
    delete_habit(hid)
