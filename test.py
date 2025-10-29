import mysql.connector
from dotenv import load_dotenv
import os

# -------------------------------------------------------------
# Load environment variables
# -------------------------------------------------------------
load_dotenv()

# -------------------------------------------------------------
# DB Configurations
# -------------------------------------------------------------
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

# -------------------------------------------------------------
# IP → Zabbix Host Group mapping
# -------------------------------------------------------------
ip_to_hostgroup = {
    "10.106.149.204": "AP_UPL_AUTOMATION-IBM-GRP",
    "10.106.154.165": "AP_VJYWDA_AUTOMATION-IBM-GRP",
    "10.106.154.229": "AP_VJYWDA_CC02_AUTOMATION-IBM-GRP",
    "10.58.120.28": "AS_GUW_AUTOMATION-IBM-GRP",
    "10.99.118.181": "AS_JOR_AUTOMATION-IBM-GRP",
    "10.137.76.165": "BH_BGP_AUTOMATION-IBM-GRP",
    "10.99.59.60": "BH_BGP_CC02_AUTOMATION-IBM-GRP",
    "10.137.37.213": "BH_CC02_RPT_RH_AUTOMATION-IBM-GRP",
    "10.99.80.252": "BH_PAT_AUTOMATION-IBM-GRP",
    "10.58.25.133": "KO_INT_RH_CC02_AUTOMATION-IBM-GRP",
    "10.73.57.53": "MP_JBL_RH_CC02_AUTOMATION-IBM-GRP",
    "10.2.53.117": "HR_CC02_MAN_RH_AUTOMATION-IBM-GRP",
    "10.55.186.53": "MH_NA2_RH_CC02_AUTOMATION-IBM-GRP",
    "10.81.80.213": "GJ_CC02_RJT_RH_AUTOMATION-IBM-GRP",
    "10.3.98.85": "UW_CC03_N81_RH_AUTOMATION-IBM-GRP",
    "10.55.213.171": "GJ_CHG_AUTOMATION-IBM-GRP",
    "10.55.254.172": "GJ_RJKT_AUTOMATION-IBM-GRP",
    "10.58.103.149": "HR_MAN_AUTOMATION-IBM-GRP",
    "10.91.138.196": "KK_HSR_RH_CC01_AUTOMATION-IBM-GRP",
    "10.91.142.213": "KK_HSR_RH_CC02_AUTOMATION-IBM-GRP",
    "10.91.79.140": "KK_MAN_AUTOMATION-IBM-GRP",
    "10.91.118.106": "KK_WHF_AUTOMATION-IBM-GRP",
    "10.99.19.108": "KO_INT_RH_CC01_AUTOMATION-IBM-GRP",
    "10.55.167.236": "MH_ESP_AUTOMATION-IBM-GRP",
    "10.55.201.124": "MH_KHA_AUTOMATION-IBM-GRP",
    "10.58.42.21": "MH_KHA_CC02_AUTOMATION-IBM-GRP",
    "10.55.185.5": "MH_NA2_RH_CC01_AUTOMATION-IBM-GRP",
    "10.55.158.106": "MP_GVPC1_AUTOMATION-IBM-GRP",
    "10.55.158.252": "MP_GVPC2_AUTOMATION-IBM-GRP",
    "10.73.51.85": "MP_JBL_RH_CC01_AUTOMATION-IBM-GRP",
    "10.55.221.60": "MU_CHD_AUTOMATION-IBM-GRP",
    "10.55.230.60": "MU_SPT_RH_CC02_AUTOMATION-IBM-GRP",
    "10.58.65.117": "MU_SPT_CC01_AUTOMATION-IBM-GRP",
    "10.19.172.92": "PB_LUD_AUTOMATION-IBM-GRP",
    "10.19.169.28": "PB_MOH_AUTOMATION-IBM-GRP",
    "10.19.208.53": "RJ_CC01_JAI_RH_AUTOMATION-IBM-GRP",
    "10.35.158.53": "RJ_CC01_JOD_RH_AUTOMATION-IBM-GRP",
    "10.19.178.236": "RJ_UDP_AUTOMATION-IBM-GRP",
    "10.137.37.149": "BH_CC01_RPT_RH_AUTOMATION-IBM-GRP",
    "10.113.146.28": "TN_SAN_RH_CC01_28_AUTOMATION-IBM-GRP",
    "10.113.156.133": "TN_SIR_RH_CC01_133_AUTOMATION-IBM-GRP",
    "10.113.157.101": "TN_SER_RH_CC01_101_AUTOMATION-IBM-GRP",
    "10.58.8.213": "TN_SIR_213_AUTOMATION-IBM-GRP",
    "10.58.9.165": "TN_SIR_165_AUTOMATION-IBM-GRP",
    "10.35.140.204": "UE_GMT_CC01_AUTOMATION-IBM-GRP",
    "10.35.145.229": "UE_GMT_CC02_AUTOMATION-IBM-GRP",
    "10.35.122.245": "UE_CC01_RH_TAR_AUTOMATION-IBM-GRP",
    "10.3.98.5": "UW_CC02_N81_RH_AUTOMATION-IBM-GRP",
    "10.99.146.5": "UW_N81_AUTOMATION-IBM-GRP",
    "10.99.75.170": "WB_KGP_AUTOMATION-IBM-GRP",
    "10.102.179.8": "WB_SIL_AUTOMATION-IBM-GRP"
}

# -------------------------------------------------------------
# Function to update both MITOVR & Zabbix DBs
# -------------------------------------------------------------
def sync_hosts_to_both():
    try:
        mito_conn = mysql.connector.connect(**mitovr_config)
        zabbix_conn = mysql.connector.connect(**zabbix_config)
        mito_cursor = mito_conn.cursor()
        zab_cursor = zabbix_conn.cursor()

        mito_updated = 0
        zab_updated = 0

        for ip, hostgroup in ip_to_hostgroup.items():
            # ---------------------------------------------------------
            # 1️⃣ Update MITOVR
            # ---------------------------------------------------------
            mito_query = """
                UPDATE tbl_autodiscovery_HealthCheck_IBM
                SET zabbix_host_name = %s
                WHERE ip_address = %s;
            """
            mito_cursor.execute(mito_query, (hostgroup, ip))
            mito_updated += mito_cursor.rowcount

            # ---------------------------------------------------------
            # 2️⃣ Update Zabbix
            # (Update host name in hosts table by matching IP in interface table)
            # ---------------------------------------------------------
            zab_query = """
                UPDATE hosts h
                JOIN interface i ON h.hostid = i.hostid
                SET h.host = %s
                WHERE i.ip = %s;
            """
            zab_cursor.execute(zab_query, (hostgroup, ip))
            zab_updated += zab_cursor.rowcount

            if mito_cursor.rowcount > 0 or zab_cursor.rowcount > 0:
                print(f"✅ Updated: {ip} → {hostgroup}")
            else:
                print(f"⚠️ No match found for IP: {ip}")

        mito_conn.commit()
        zabbix_conn.commit()

        print(f"\n✅ MITOVR updates: {mito_updated}")
        print(f"✅ Zabbix updates: {zab_updated}")

    except mysql.connector.Error as err:
        print(f"❌ Database Error: {err}")
    except Exception as e:
        print(f"❌ Unexpected Error: {e}")
    finally:
        if 'mito_cursor' in locals(): mito_cursor.close()
        if 'zab_cursor' in locals(): zab_cursor.close()
        if 'mito_conn' in locals(): mito_conn.close()
        if 'zabbix_conn' in locals(): zabbix_conn.close()
        print("\n🔒 Connections closed.")

# -------------------------------------------------------------
# Run the sync
# -------------------------------------------------------------
if __name__ == "__main__":
    sync_hosts_to_both()
