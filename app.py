from flask import Flask, render_template, request, redirect, url_for
import os, json, shutil, sqlite3, time, threading, socket, platform

APP_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(APP_DIR, "tickets.db")
CFG_PATH = os.path.join(APP_DIR, "config.json")

def load_cfg():
    with open(CFG_PATH, "r") as f:
        return json.load(f)

def db():
    con = sqlite3.connect(DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    return con

def init_db():
    con = db()
    con.execute(
        "CREATE TABLE IF NOT EXISTS tickets("
        "id INTEGER PRIMARY KEY AUTOINCREMENT,"
        "created_at INTEGER NOT NULL,"
        "severity TEXT NOT NULL,"
        "host TEXT NOT NULL,"
        "issue TEXT NOT NULL,"
        "status TEXT NOT NULL)"
    )
    con.commit()
    con.close()

def now():
    return int(time.time())

def fmt_ts(ts):
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))

def host_id():
    return socket.gethostname()

def disk_usage_percent(path):
    total, used, free = shutil.disk_usage(path)
    return 0 if total == 0 else (used / total) * 100.0

def cpu_load():
    if hasattr(os, "getloadavg"):
        la = os.getloadavg()
        return float(la[0])
    return None

def upsert_ticket(con, severity, issue, dedupe_seconds):
    h = host_id()
    cutoff = now() - dedupe_seconds
    row = con.execute(
        "SELECT id FROM tickets WHERE host=? AND issue=? AND status='OPEN' AND created_at>=? ORDER BY created_at DESC LIMIT 1",
        (h, issue, cutoff),
    ).fetchone()
    if row:
        return None
    con.execute(
        "INSERT INTO tickets(created_at, severity, host, issue, status) VALUES(?,?,?,?, 'OPEN')",
        (now(), severity, h, issue),
    )
    con.commit()
    return True

def monitor_loop(stop_event):
    cfg = load_cfg()
    poll = int(cfg.get("poll_seconds", 15))
    disk_path = cfg.get("disk_path", "/")
    disk_warn = float(cfg.get("disk_warn_percent", 85))
    disk_crit = float(cfg.get("disk_crit_percent", 92))
    load_warn = float(cfg.get("load_warn", 2.0))
    load_crit = float(cfg.get("load_crit", 4.0))
    dedupe = int(cfg.get("dedupe_seconds", 3600))
    while not stop_event.is_set():
        try:
            con = db()
            du = disk_usage_percent(disk_path)
            if du >= disk_crit:
                upsert_ticket(con, "CRITICAL", f"Disk usage {du:.1f}% on {disk_path}", dedupe)
            elif du >= disk_warn:
                upsert_ticket(con, "HIGH", f"Disk usage {du:.1f}% on {disk_path}", dedupe)
            la = cpu_load()
            if la is not None:
                if la >= load_crit:
                    upsert_ticket(con, "CRITICAL", f"High CPU load {la:.2f}", dedupe)
                elif la >= load_warn:
                    upsert_ticket(con, "MEDIUM", f"Elevated CPU load {la:.2f}", dedupe)
            con.close()
        except Exception:
            pass
        stop_event.wait(poll)

app = Flask(__name__)
init_db()
stop_event = threading.Event()
threading.Thread(target=monitor_loop, args=(stop_event,), daemon=True).start()

@app.route("/", methods=["GET"])
def index():
    cfg = load_cfg()
    disk_path = cfg.get("disk_path", "/")
    du = disk_usage_percent(disk_path)
    la = cpu_load()
    con = db()
    rows = con.execute("SELECT * FROM tickets ORDER BY created_at DESC LIMIT 200").fetchall()
    con.close()
    tickets = []
    for r in rows:
        tickets.append({
            "id": r["id"],
            "created_at": fmt_ts(r["created_at"]),
            "severity": r["severity"],
            "host": r["host"],
            "issue": r["issue"],
            "status": r["status"],
        })
    sysinfo = {
        "host": host_id(),
        "os": platform.platform(),
        "python": platform.python_version(),
        "disk_path": disk_path,
        "disk_usage": f"{du:.1f}%",
        "cpu_load_1m": ("n/a" if la is None else f"{la:.2f}"),
    }
    return render_template("index.html", sysinfo=sysinfo, tickets=tickets)

@app.route("/close/<int:tid>", methods=["POST"])
def close_ticket(tid):
    con = db()
    con.execute("UPDATE tickets SET status='CLOSED' WHERE id=?", (tid,))
    con.commit()
    con.close()
    return redirect(url_for("index"))

@app.route("/new", methods=["POST"])
def new_ticket():
    severity = (request.form.get("severity") or "LOW").strip().upper()
    issue = (request.form.get("issue") or "").strip()
    if not issue:
        return redirect(url_for("index"))
    con = db()
    con.execute(
        "INSERT INTO tickets(created_at, severity, host, issue, status) VALUES(?,?,?,?, 'OPEN')",
        (now(), severity, host_id(), issue),
    )
    con.commit()
    con.close()
    return redirect(url_for("index"))

@app.route("/health", methods=["GET"])
def health():
    return {"ok": True}

if __name__ == "__main__":
    cfg = load_cfg()
    port = int(cfg.get("port", 5050))
    app.run(host="127.0.0.1", port=port, debug=False)
