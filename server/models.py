from server.config import db, bcrypt
from sqlalchemy.ext.hybrid import hybrid_property

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    _password_hash = db.Column(db.String(128), nullable=False)
    
    # Relationship: A user owns many notes
    notes = db.relationship('Note', backref='user', lazy=True, cascade="all, delete-orphan")

    @hybrid_property
    def password_hash(self):
        raise AttributeError('Password hashes cannot be read directly.')

    @password_hash.setter
    def password_hash(self, password):
        # Hashes user password securely before saving to the DB
        self._password_hash = bcrypt.generate_password_hash(password).decode('utf-8')

    def authenticate(self, password):
        return bcrypt.check_password_hash(self._password_hash, password)

    def to_dict(self):
        return {"id": self.id, "username": self.username}


class Note(db.Model):
    __tablename__ = 'notes'
    
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    content = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(50), default="General") # Custom Field 1
    is_pinned = db.Column(db.Boolean, default=False)       # Custom Field 2
    
    # Ownership field mapping the note back to its specific User creator
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "content": self.content,
            "category": self.category,
            "is_pinned": self.is_pinned,
            "user_id": self.user_id
        }