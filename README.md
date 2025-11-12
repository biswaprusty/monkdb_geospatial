## Emergency Response Locator (PostgreSQL + PostGIS + Python)

## Overview — What does this project do?
The **Emergency Response Locator** is a **geolocation-based backend system** designed to help users find the **nearest emergency services** such as hospitals, police stations, and ambulance hubs. It stores service data in a **PostgreSQL database** enhanced with **PostGIS**.

---
## ⚙️ Project Structure
```
emergency-response-locator/
│
├── scripts/
│   └── 1_setup_db.py          # Main Python script for DB setup and seeding data
│
├── env/                       # Python virtual environment (ignored by git)
│
├── requirements.txt            # Dependencies list
│
└── README.md                   # Project Documentation
```

---
## 🎯 Project Objective
> Build a reliable **geospatial backend** that can store, query, and analyze real-world emergency service locations — forming the foundation for a full-stack app.

---
## 🧩 Core Components
| Layer | Technology | Description |
|-------|-------------|-------------|
| Database | PostgreSQL 16 + PostGIS | Stores and indexes geospatial data |
| Backend Script | Python 3 + psycopg2 | Connects, initializes DB, seeds data |
| Data Fields | service_id, name, type, location, details | Describes each emergency service |
| Connection Method | Unix Socket `/var/run/postgresql` | Prevents TCP conflicts with Docker |

---
## 🧰 How It Was Fixed
1. Diagnosed Docker port conflict using `sudo lsof -iTCP:5432 -sTCP:LISTEN -P -n`
2. Connected via Unix socket (`psql -U biswa -d monkdb`)
3. Created role and DB:
   ```bash
   sudo -u postgres psql -c "CREATE ROLE biswa WITH LOGIN PASSWORD '******' CREATEDB;"
   sudo -u postgres psql -c "CREATE DATABASE monkdb OWNER biswa;"
   ```
4. Installed PostGIS:
   ```bash
   sudo apt install postgis postgresql-16-postgis-3 -y
   sudo -u postgres psql -d monkdb -c "CREATE EXTENSION IF NOT EXISTS postgis;"
   ```
5. Updated Python script to connect via socket first and use proper PostGIS types.

## 🧾 Verifying Data
```bash
psql -U biswa -d monkdb
```
```sql
SELECT service_id, name, type, ST_AsText(location), details FROM emergency_services;
```

---
## 🧰 .env.example
```bash
PGHOST=/var/run/postgresql
PGPORT=5433
PGDATABASE=monkdb
PGUSER=biswa
PGPASSWORD=changeme
```

---
## 📘 Setup Instructions
```bash
git clone https://github.com/<your-username>/emergency-response-locator.git
cd emergency-response-locator
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
sudo -u postgres psql -c "CREATE ROLE biswa WITH LOGIN PASSWORD 'yourpassword' CREATEDB;"
sudo -u postgres psql -c "CREATE DATABASE monkdb OWNER biswa;"
sudo apt install postgis postgresql-16-postgis-3 -y
sudo pg_ctlcluster 16 main restart
sudo -u postgres psql -d monkdb -c "CREATE EXTENSION IF NOT EXISTS postgis;"
python3 scripts/1_setup_db.py
```

Expected output:
```
✅ Connected via Unix socket
✅ Ensured PostGIS extension exists
✅ Table ensured: emergency_services
✅ Sample emergency services inserted successfully!
```

---
## 🔍 Common Problems & Solutions
| Problem | Likely Cause | Solution |
|----------|---------------|----------|
| FATAL trust authentication failed | Docker container on port 5432 | Use Unix socket or stop Docker |
| type geometry does not exist | PostGIS not installed | Install PostGIS |
| relation already exists | Rerun script | Safe to ignore |

---
## 🔎 Example Query — Find Nearest Service
```sql
SELECT name, type, 
       ST_Distance(location, ST_GeomFromText('POINT(77.6000 12.9750)', 4326)) AS distance
FROM emergency_services
ORDER BY distance
LIMIT 1;
```
## 📸 Screenshots

### ✅ Database Connection Successful
![Database Connection Successful](images/MonkDB_Connection.png)

### 📊 Emergency Services Table
![Table Data](images/Table_View_Connection.png)

### Overall Flow
![Connection](images/UnixSocketConnection.png)


---
## ❤️ Credits
Developed by **Biswa Prusty**   
Technologies: *Python · PostgreSQL · PostGIS · Docker · Linux*
