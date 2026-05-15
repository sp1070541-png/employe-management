from Database.db import db
from Modules.department import Department


def create_department(data):
    try:
        name = data.get("name", "").strip()

        if not name:
            return {"message": "Department name is required."}, 400

        existing = Department.query.filter(
            Department.name.ilike(name)
        ).first()

        if existing:
            return {"message": f"Department '{name}' already exists."}, 409

        dept = Department(name=name)
        db.session.add(dept)
        db.session.commit()

        return {"message": "Department created successfully.", "data": dept.to_dict()}, 201

    except Exception as e:
        db.session.rollback()
        return {"message": f"Internal server error: {str(e)}"}, 500


def get_all_departments():
    try:
        departments = Department.query.all()

        if not departments:
            return {"message": "No departments found.", "data": []}, 200

        return {
            "message": "Departments fetched successfully.",
            "data": [dept.to_dict() for dept in departments]
        }, 200

    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500


def get_department_by_id(dept_id):
    try:
        dept = db.session.get(Department, dept_id)

        if not dept:
            return {"message": f"Department with ID {dept_id} not found."}, 404

        return {"message": "Department fetched successfully.", "data": dept.to_dict()}, 200

    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500


def update_department(dept_id, data):
    try:
        dept = db.session.get(Department, dept_id)

        if not dept:
            return {"message": f"Department with ID {dept_id} not found."}, 404

        name = data.get("name", "").strip()

        if not name:
            return {"message": "Department name is required."}, 400

        conflict = Department.query.filter(
            Department.name.ilike(name),
            Department.id != dept_id
        ).first()

        if conflict:
            return {"message": f"Another department named '{name}' already exists."}, 409

        dept.name = name
        db.session.commit()

        return {"message": "Department updated successfully.", "data": dept.to_dict()}, 200

    except Exception as e:
        db.session.rollback()
        return {"message": f"Internal server error: {str(e)}"}, 500


def delete_department(dept_id):
    try:
        dept = db.session.get(Department, dept_id)

        if not dept:
            return {"message": f"Department with ID {dept_id} not found."}, 404

        # Block delete if employees are linked to this department
        employee_count = len(dept.employee_details) if dept.employee_details else 0
        if employee_count > 0:
            return {
                "message": (
                    f"Cannot delete '{dept.name}'. "
                    f"{employee_count} employee(s) are assigned to this department. "
                    f"Please reassign or remove them first."
                )
            }, 400

        name = dept.name
        db.session.delete(dept)
        db.session.commit()

        return {"message": f"Department '{name}' deleted successfully."}, 200

    except Exception as e:
        db.session.rollback()
        return {"message": f"Internal server error: {str(e)}"}, 500


def search_department_by_name(name):
    try:
        departments = Department.query.filter(
            Department.name.ilike(f"%{name}%")
        ).all()

        if not departments:
            return {"message": f"No departments found matching '{name}'.", "data": []}, 404

        return {
            "message": "Departments found.",
            "data": [dept.to_dict() for dept in departments]
        }, 200

    except Exception as e:
        return {"message": f"Internal server error: {str(e)}"}, 500