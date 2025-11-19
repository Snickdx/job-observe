from App.database import db

class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    employer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    # Relationships
    employer = db.relationship('User', backref='jobs')
    applications = db.relationship('Application', backref='job', lazy=True, cascade='all, delete-orphan')
    
    def __init__(self, title, description, employer_id):
        self.title = title
        self.description = description
        self.employer_id = employer_id
    
    def get_json(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'employer_id': self.employer_id,
            'employer_username': self.employer.username if self.employer else None,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'applications_count': len(self.applications)
        }

