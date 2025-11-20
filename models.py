# app/models.py
from flask_sqlalchemy import SQLAlchemy
from passlib.hash import pbkdf2_sha256  # PASSLIB SE HASHING

db = SQLAlchemy()  # DB OBJECT

def get_user_model(db):
    """
    User model factory function
    Returns: User class with pbkdf2_sha256_hash column
    """
    class User(db.Model):
        __tablename__ = 'user'

        # COLUMNS
        id = db.Column(db.Integer, primary_key=True, autoincrement=True)
        username = db.Column(db.String(80), unique=True, nullable=False, index=True)
        pbkdf2_sha256_hash = db.Column(db.String(255), nullable=False)  # NEW COLUMN NAME

        # SET PASSWORD (ENCRYPT)
        def set_password(self, password):
            """
            Password ko pbkdf2_sha256 se hash karke save karta hai
            """
            self.pbkdf2_sha256_hash = pbkdf2_sha256.hash(password)

        # CHECK PASSWORD (VERIFY)
        def check_password(self, password):
            """
            User ka password verify karta hai
            """
            return pbkdf2_sha256.verify(password, self.pbkdf2_sha256_hash)

        # STRING REPRESENTATION
        def __repr__(self):
            return f'<User {self.username}>'

    return User
