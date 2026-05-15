from Database.db import db
from datetime import date


class Attendance(db.Model):
    __tablename__ = "attendance"

    id = db.Column(db.Integer, primary_key=True)

    employee_id = db.Column(
        db.Integer,
        db.ForeignKey("employee_details.id"),
        nullable=False
    )

    date = db.Column(db.Date, default=date.today, nullable=False)

    # P = Present
    # HD = Half Day
    # L = Paid Leave
    # UL = Unpaid Leave
    # A = Absent
    status = db.Column(db.String(2), nullable=False)