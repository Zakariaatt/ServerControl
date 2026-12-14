import os
from dotenv import load_dotenv
from flask import Flask, render_template
import subprocess
import pymysql

app = Flask(__name__)
load_dotenv()

def save_status(temperature, disk, uptime):
    connection = pymysql.connect(
        host="localhost",
        user="rif",
        password=os.getenv("DB_PASSWORD"),
        database="servercontrol"
    )

    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO server_status (temperature, disk_usage, uptime) VALUES (%s,%s,%s)",
        (temperature, disk, uptime)
    )

    connection.commit()
    connection.close()


@app.route("/")
def home():
    uptime = subprocess.getoutput("uptime -p")

    disk_usage = subprocess.getoutput(
        "df -h / | tail -1 | awk '{print $5}'"
    )

    temperature_text = subprocess.getoutput(
        "vcgencmd measure_temp"
    )

    temperature = float(
        temperature_text.replace("temp=", "").replace("'C", "")
    )

    network = subprocess.getoutput(
        "ping -c 1 -W 2 1.1.1.1"
    )
    wifi_name = subprocess.getoutput("iwgetid -r")

    if "1 received" in network or "1 packets received" in network:
        network_status = "Tilkoblet"
    else:
        network_status = "Ingen internettforbindelse"

    jellyfin = subprocess.getoutput(
        "systemctl status jellyfin.service | grep 'Active:' | awk '{print $2}'"
        )

    users = subprocess.getoutput(
        "awk -F: '$3 >= 1000 && $3 < 65534 {print $1}' /etc/passwd"
    )

    logged_in_users = subprocess.getoutput(
        "who | awk '{print $1}' | sort | uniq"
    )

    save_status(temperature, disk_usage, uptime)

    return render_template(
        "index.html",
        uptime=uptime,
        disk=disk_usage,
        temperature=temperature,
        network_status=network_status,
        wifi_name=wifi_name,
        jellyfin=jellyfin,
        users=users,
        logged_in_users=logged_in_users
    )

@app.route("/historikk")
def historikk():
    connection = pymysql.connect(
        host="localhost",
        user="rif",
        password=os.getenv("DB_PASSWORD"),
        database="servercontrol"
    )

    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM server_status ORDER BY id DESC LIMIT 5"
    )

    history = cursor.fetchall()

    connection.close()

    return render_template(
        "history.html",
        history=history
    )
app.run(host="0.0.0.0", port=5000)
