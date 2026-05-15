from flask_restx import Namespace, Resource, fields
from flask import request
from services.attendance_service import (
    mark_attendance_and_get_salary,
    get_salary_anytime,
    get_today_summary
)

attendance_rout = Namespace(
    "attendance",
    description="Attendance API"
)

attendance_model = attendance_rout.model(
    "Attendance",
    {
        "employee_id": fields.Integer(required=True),
        "status": fields.String(
            required=True,
            description="P, HD, L, UL, A"
        )
    }
)


@attendance_rout.route("/mark")
class MarkAttendance(Resource):

    @attendance_rout.expect(attendance_model)
    def post(self):
        data = request.get_json()

        return mark_attendance_and_get_salary(
            employee_id=data["employee_id"],
            status=data["status"]
        )


@attendance_rout.route("/salary/<int:employee_id>")
class Salary(Resource):

    def get(self, employee_id):
        return get_salary_anytime(employee_id)
    


@attendance_rout.route("/today/summary")
class TodaySummary(Resource):

    def get(self):
        return get_today_summary()