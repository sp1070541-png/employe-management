from Database.db import db


class Department(db.Model):
    __tablename__ = "departments"

    id   = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), unique=True, nullable=False)

    employee_details = db.relationship(
        "Employee",
        backref="department",
        lazy=True
    )

    def to_dict(self):
        return {
            "id":   self.id,
            "name": self.name,
        }

    def __repr__(self):
        return f"<Department id={self.id} name={self.name}>"