#!/usr/bin/env python3
"""
scripts/1_setup_db.py

Tries to connect via Unix socket first (recommended for local Debian-managed Postgres),
then falls back to TCP (localhost). Creates PostGIS extension, table, and inserts sample data.
"""

import psycopg2
import json
import os
import sys
from psycopg2 import OperationalError

DB_NAME = "monkdb"
DB_USER = "biswa"
DB_PASSWORD = os.environ.get("PGPASSWORD", "162498")   # will use env var if set
SOCKET_DIR = "/var/run/postgresql"
SOCKET_PORT = 5433   # your socket reported port 5433 earlier
TCP_PORTS_TO_TRY = [5433, 5432]  # try these TCP ports (order: prefer 5433 then 5432)

def try_connect_socket():
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            host=SOCKET_DIR,
            port=SOCKET_PORT
            # no password required for peer auth over socket when run as the same OS user
        )
        print(f"✅ Connected via Unix socket ({SOCKET_DIR} port {SOCKET_PORT})")
        return conn
    except OperationalError as e:
        print(f"socket connect failed: {e}")
        return None

def try_connect_tcp(port, password=None):
    try:
        conn = psycopg2.connect(
            dbname=DB_NAME,
            user=DB_USER,
            password=password,
            host="localhost",
            port=port
        )
        print(f"✅ Connected via TCP localhost:{port}")
        return conn
    except OperationalError as e:
        print(f"tcp connect to localhost:{port} failed: {e}")
        return None

def get_connection():
    # 1) try socket
    conn = try_connect_socket()
    if conn:
        return conn

    # 2) try tcp ports (use password if available)
    for p in TCP_PORTS_TO_TRY:
        conn = try_connect_tcp(p, password=DB_PASSWORD)
        if conn:
            return conn

    print("❌ All connection attempts failed. Aborting.")
    sys.exit(1)

def main():
    conn = get_connection()
    cur = conn.cursor()

    # ensure postgis extension exists (requires postgis installed on server)
    try:
        cur.execute("CREATE EXTENSION IF NOT EXISTS postgis;")
        conn.commit()
        print("✅ Ensured PostGIS extension exists (or created it).")
    except Exception as e:
        # continue — if PostGIS not available, CREATE EXTENSION will raise; user can install
        print("⚠️ Warning: could not create PostGIS extension:", e)
        conn.rollback()

    # create table with correct PostgreSQL types
    cur.execute("""
    CREATE TABLE IF NOT EXISTS emergency_services (
        service_id INTEGER PRIMARY KEY,
        name VARCHAR(255),
        type VARCHAR(50),
        location geometry(Point, 4326),
        details JSONB
    );
    """)
    conn.commit()
    print("✅ Table ensured: emergency_services")

    # sample data (WKT strings use 'POINT(lon lat)')
    services = [
        (1, 'City Hospital', 'hospital', 'POINT(77.5946 12.9716)', {"available": True, "capacity": 40}),
        (2, 'Metro Hospital', 'hospital', 'POINT(77.6100 12.9750)', {"available": False, "capacity": 0}),
        (3, 'Central Police Station', 'police', 'POINT(77.5980 12.9800)', {"available": True, "officers": 8}),
        (4, 'Ambulance Hub', 'ambulance', 'POINT(77.6200 12.9700)', {"available": True, "vehicles": 5})
    ]

    insert_sql = """
    INSERT INTO emergency_services (service_id, name, type, location, details)
    VALUES (%s, %s, %s, ST_GeomFromText(%s, 4326), %s)
    ON CONFLICT (service_id) DO NOTHING;
    """

    for s in services:
        cur.execute(insert_sql, (s[0], s[1], s[2], s[3], json.dumps(s[4])))

    conn.commit()
    cur.close()
    conn.close()
    print("✅ Sample emergency services inserted successfully!")

if __name__ == "__main__":
    main()
