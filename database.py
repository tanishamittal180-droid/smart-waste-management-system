import sqlite3
import os

DB_PATH = "data/waste.db"

def create_database():

    os.makedirs("data", exist_ok=True)

    conn = sqlite3.connect(DB_PATH)

    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS waste_data(

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        timestamp TEXT,
        bin_id TEXT,

        distance REAL,
        fill_percentage REAL,

        temperature REAL,
        humidity REAL,
        gas_level REAL,

        health_score REAL,
        risk_level TEXT,

        status TEXT,
        alert TEXT
    )
    """)

    conn.commit()
    conn.close()


def insert_data(data):

    conn = sqlite3.connect(DB_PATH)

    cur = conn.cursor()

    cur.execute("""
    INSERT INTO waste_data(

        timestamp,
        bin_id,

        distance,
        fill_percentage,

        temperature,
        humidity,
        gas_level,

        health_score,
        risk_level,

        status,
        alert

    )

    VALUES(?,?,?,?,?,?,?,?,?,?,?)

    """,

    (
        data["timestamp"],
        data["bin_id"],

        data["distance"],
        data["fill_percentage"],

        data["temperature"],
        data["humidity"],
        data["gas_level"],

        data["health_score"],
        data["risk_level"],

        data["status"],
        data["alert"]
    ))

    conn.commit()
    conn.close()