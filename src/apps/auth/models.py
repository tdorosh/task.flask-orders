from sqlalchemy import CheckConstraint

from extensions import db


class User(db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False, nullable=False)
    is_staff = db.Column(db.Boolean, default=False, nullable=False)

    __table_args__ = (
        CheckConstraint("trim(email) != ''", name="check_user_email_not_empty"),
    )

    def __repr__(self):
        return f"<User {self.id}: {self.email}>"
