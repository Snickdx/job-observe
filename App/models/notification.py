from App.database import db
from datetime import datetime

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    application_id = db.Column(db.Integer, db.ForeignKey('application.id'), nullable=False)
    message = db.Column(db.Text, nullable=False)
    read = db.Column(db.Boolean, default=False, nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    
    # Relationships
    employer = db.relationship('User', backref='notifications')
    job = db.relationship('Job', backref='notifications')
    application = db.relationship('Application', backref='notifications')
    
    def __init__(self, employer_id, job_id, application_id, message):
        self.employer_id = employer_id
        self.job_id = job_id
        self.application_id = application_id
        self.message = message
        self.read = False
    
    def get_json(self):
        return {
            'id': self.id,
            'employer_id': self.employer_id,
            'job_id': self.job_id,
            'job_title': self.job.title if self.job else None,
            'application_id': self.application_id,
            'applicant_username': self.application.applicant.username if self.application and self.application.applicant else None,
            'message': self.message,
            'read': self.read,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def mark_as_read(self):
        """Mark notification as read"""
        self.read = True
        db.session.commit()

