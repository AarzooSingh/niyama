from datetime import datetime, timedelta

FREQUENCY_DAYS = {
    "daily": 1, "weekly": 7, "monthly": 30, "quarterly": 91,
    "half-yearly": 182, "annual": 365, "yearly": 365,
    "continuous": None, "unspecified": None,
}


def next_due_date(how_often, start_date):
    """When is this rule next due?"""
    days = FREQUENCY_DAYS.get(how_often.strip().lower())
    if days is None:
        return None
    start = datetime.strptime(start_date[:10], "%Y-%m-%d")
    return start + timedelta(days=days)


def days_until(due_date):
    """How many days until it's due? Negative means it's overdue."""
    if due_date is None:
        return None
    return (due_date.date() - datetime.now().date()).days


def get_status(how_often, start_date):
    """Traffic light: OVERDUE (past due), ALERT (due in 7 days), DUE SOON (14 days), or OK."""
    due = next_due_date(how_often, start_date)
    if due is None:
        return {"status": "OK", "due": None, "days_left": None}
    left = days_until(due)
    if left < 0:
        return {"status": "OVERDUE", "due": due, "days_left": left}
    elif left <= 7:
        return {"status": "ALERT", "due": due, "days_left": left}
    elif left <= 14:
        return {"status": "DUE SOON", "due": due, "days_left": left}
    else:
        return {"status": "OK", "due": due, "days_left": left}


if __name__ == "__main__":
    old = (datetime.now() - timedelta(days=360)).strftime("%Y-%m-%d")
    print("Annual rule from 360 days ago:", get_status("Annual", old))

    recent = (datetime.now() - timedelta(days=6)).strftime("%Y-%m-%d")
    print("Weekly rule from 6 days ago:", get_status("Weekly", recent))

    overdue = (datetime.now() - timedelta(days=400)).strftime("%Y-%m-%d")
    print("Annual rule from 400 days ago:", get_status("Annual", overdue))

    continuous = (datetime.now() - timedelta(days=5)).strftime("%Y-%m-%d")
    print("Continuous rule:", get_status("Continuous", continuous))
