
from dotenv import load_dotenv
import mysql.connector
import os
import json

# Load environment variables
load_dotenv()

# ---- Load config.json ----
with open("config.json", "r") as f:
    config = json.load(f)

# ---- Select vendor ----
vendor = "IBM"   # You can change this to "Cisco" or "Ericsson"
vendor_conf = config.get(vendor)

if not vendor_conf:
    print(f"❌ Vendor '{vendor}' not found in config.json")
    exit(1)

table_name = vendor_conf["table"]
select_query = vendor_conf["select_query"]
upsert_query = vendor_conf["upsert_query"]

# ---- Database Connections ----
mitovr_config = {
    "host": os.getenv("MITOVR_DB_HOST"),
    "port": int(os.getenv("MITOVR_DB_PORT")),
    "user": os.getenv("MITOVR_DB_USER"),
    "password": os.getenv("MITOVR_DB_PASS"),
    "database": os.getenv("MITOVR_DB_NAME")
}

zabbix_config = {
    "host": os.getenv("ZABBIX_DB_HOST"),
    "port": int(os.getenv("ZABBIX_DB_PORT")),
    "user": os.getenv("ZABBIX_DB_USER"),
    "password": os.getenv("ZABBIX_DB_PASS"),
    "database": os.getenv("ZABBIX_DB_NAME")
}

try:
    # Connect to MITOVR
    mitovr_conn=mysql.connector.connect(**mitovr_config)
    mitovr_cursor=mitovr_conn.cursor(dictionary=True)
    print("✅ Connected to MITOVR database.\n")
    
    # Extract all records
    mitovr_cursor.execute(select_query)
    rows= mitovr_cursor.fetchall()

    print(f"📦 {len(rows)} rows fetched from {table_name}.\n")
    
    if rows:
        print("🔹 Sample record:")
        print(json.dumps(rows[0], indent=4, default=str))
    else:
        print("⚠️ No data found for this vendor.")

    # Connect to Zabbix DB
    zabbix_conn = mysql.connector.connect(**zabbix_config)
    zabbix_cursor = zabbix_conn.cursor()
    print("✅ Connected to Zabbix database.")

     # Insert or update dynamically
    for row in rows:
        values = (
            row.get("id"),
            row.get("neid"),
            row.get("host_name"),
            row.get("ip_address"),
            row.get("circle_code"),
            row.get("zabbix_host_name"),
            row.get("last_updated"),
            row.get("status"),
            row.get("automation"),
            row.get("ip_type"),
            row.get("vendor")           
        )
        zabbix_cursor.execute(upsert_query, values)

except mysql.connector.Error as err:
    print(f"❌ Database Error: {err}")

finally:
    if 'mitovr_cursor' in locals():
        mitovr_cursor.close()
    if 'mitovr_conn' in locals():
        mitovr_conn.close()
    print("\n🔒 Connection closed.")