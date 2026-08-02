import sqlite3
from datetime import datetime

DB = "niyama.db"

REVIEW_CONFIDENCE_THRESHOLD = 85


def init_db():
    """Create the storage. Run this once at the start."""
    conn = sqlite3.connect(DB)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS rules (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            clause TEXT,
            who TEXT,
            what TEXT,
            how_often TEXT,
            confidence INTEGER,
            status TEXT DEFAULT 'pending',
            added_on TEXT
        )
    """)
    conn.commit()
    conn.close()


def _needs_review(rule):
    """Same check as reader.needs_human_review: low confidence or unclear frequency."""
    if rule.get("confidence", 0) < REVIEW_CONFIDENCE_THRESHOLD:
        return True
    if "unspecified" in str(rule.get("how_often", "")).lower():
        return True
    return False


def save_rule(rule):
    """Save one rule (a dictionary). Rules that need human review are flagged as such."""
    status = "needs_review" if _needs_review(rule) else "pending"
    conn = sqlite3.connect(DB)
    conn.execute(
        "INSERT INTO rules (clause, who, what, how_often, confidence, status, added_on) VALUES (?,?,?,?,?,?,?)",
        (rule["clause"], rule["who"], rule["what"], rule["how_often"],
         rule.get("confidence", 80), status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
    )
    conn.commit()
    conn.close()


def get_all_rules():
    """Get back all saved rules."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM rules ORDER BY clause").fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_rules_by_status(status):
    """Get all rules with a given status (e.g. 'pending', 'needs_review', 'approved')."""
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    rows = conn.execute("SELECT * FROM rules WHERE status = ? ORDER BY clause", (status,)).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def get_pending_rules():
    """Rules still awaiting human review (low confidence or unclear frequency)."""
    return get_rules_by_status("needs_review")


def approve_rule(rule_id):
    """Mark a rule as approved by a human."""
    conn = sqlite3.connect(DB)
    conn.execute("UPDATE rules SET status = 'approved' WHERE id = ?", (rule_id,))
    conn.commit()
    conn.close()


if __name__ == "__main__":
    init_db()
    save_rule({"clause": "4.2", "who": "Stock brokers",
               "what": "Submit net-worth certificate", "how_often": "Annual", "confidence": 95})
    save_rule({"clause": "9.2", "who": "Stock brokers",
               "what": "Safekeeping of client securities", "how_often": "Unspecified", "confidence": 40})
    print("Saved rules:")
    for r in get_all_rules():
        print(r)
    print("\nNeeding human review:")
    for r in get_pending_rules():
        print(r)
