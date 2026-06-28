from sqlalchemy import CheckConstraint

from extensions import db


class Client(db.Model):
    __tablename__ = "clients"

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer, db.ForeignKey("users.id"), unique=True, nullable=False
    )
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))

    user = db.relationship("User", backref="client")

    __table_args__ = (
        CheckConstraint("trim(name) != ''", name="check_client_name_not_empty"),
        CheckConstraint(
            "phone IS NULL OR trim(phone) != ''", name="check_client_phone_not_empty"
        ),
    )

    def __repr__(self):
        return f"<Client {self.id}: {self.name}>"
