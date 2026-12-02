from datetime import datetime, timedelta


def generate_due_date(borrow_date_str=None, loan_days=14):
    start = (
        datetime.strptime(borrow_date_str, "%Y-%m-%d")
        if borrow_date_str
        else datetime.now()
    )
    return (start + timedelta(days=loan_days)).strftime("%Y-%m-%d")


def calculate_late_fee(due_date_str, return_date_str=None, daily_rate=2.0):
    due_date = datetime.strptime(due_date_str, "%Y-%m-%d").date()
    returned_on = (
        datetime.strptime(return_date_str, "%Y-%m-%d").date()
        if return_date_str
        else datetime.now().date()
    )
    overdue_days = (returned_on - due_date).days
    return round(max(0, overdue_days) * daily_rate, 2)