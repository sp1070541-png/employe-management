from Modules.attendance_module import Attendance
from Modules.employee_module import Employee
from Database.db import db
from datetime import date
from sqlalchemy import func
from Utils.responce import SUCCESS_RESPONCE, ERROR_RESPONCE

PAID_LEAVES = 2


STATUS_IMPACT = {
    "P": 0,
    "HD": 0.5,
    "L": 0,
    "UL": 1,
    "A": 1
}


def mark_attendance_and_get_salary(employee_id, status):

    today = date.today()

    if status not in STATUS_IMPACT:
        return ERROR_RESPONCE("Invalid attendance status", 400)

    existing = Attendance.query.filter_by(
        employee_id=employee_id,
        date=today
    ).first()

    if existing:
        return ERROR_RESPONCE("Attendance already marked today", 400)

    employee = Employee.query.get(employee_id)
    if not employee:
        return ERROR_RESPONCE("Employee not found", 404)

    attendance = Attendance(
        employee_id=employee_id,
        status=status
    )

    db.session.add(attendance)
    db.session.commit()

    return get_salary_anytime(employee_id)


def get_salary_anytime(employee_id):

    employee = Employee.query.get(employee_id)
    if not employee:
        return ERROR_RESPONCE("Employee not found", 404)

    records = Attendance.query.filter_by(
        employee_id=employee_id
    ).all()

    total_days_deduction = 0
    paid_leave_used = 0

    for record in records:
        if record.status == "L":
            paid_leave_used += 1
            if paid_leave_used > PAID_LEAVES:
                total_days_deduction += 1
        else:
            total_days_deduction += STATUS_IMPACT.get(record.status, 0)

    per_day_salary = employee.salary / 30
    salary_cut = total_days_deduction * per_day_salary
    final_salary = employee.salary - salary_cut

    return SUCCESS_RESPONCE(
        "Salary details",
        {
            "employee_id": employee.id,
            "employee_name": employee.name,
            "base_salary": employee.salary,
            "paid_leaves_allowed": PAID_LEAVES,
            "paid_leaves_used": paid_leave_used,
            "total_deduction_days": total_days_deduction,
            "salary_cut": round(salary_cut, 2),
            "final_salary": round(final_salary, 2)
        }
    )



def get_today_summary():

    today = date.today()

    present = Attendance.query.filter_by(date=today, status="P").count()
    absent  = Attendance.query.filter_by(date=today, status="A").count()
    half_day = Attendance.query.filter_by(date=today, status="HD").count()
    leave   = Attendance.query.filter_by(date=today, status="L").count()
    un_leave = Attendance.query.filter_by(date=today, status="UL").count()

    total_marked = present + absent + half_day + leave + un_leave

    return SUCCESS_RESPONCE(
        "Today attendance summary",
        {
            "date": str(today),
            "present":  present,
            "absent":   absent,
            "half_day": half_day,
            "leave":    leave,
            "unpaid_leave": un_leave,
            "total_marked": total_marked
        }
    )