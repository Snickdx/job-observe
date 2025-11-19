from App.database import db

class JobSubscription(db.Model):
    """Tracks which employers are watching/subscribed to which jobs"""
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now(), nullable=False)
    
    # Relationships
    employer = db.relationship('User', backref='job_subscriptions')
    job = db.relationship('Job', backref='subscribers')
    
    # Ensure one subscription per employer per job
    __table_args__ = (db.UniqueConstraint('employer_id', 'job_id', name='unique_employer_job_subscription'),)
    
    def __init__(self, employer_id, job_id):
        self.employer_id = employer_id
        self.job_id = job_id
    
    def get_json(self):
        return {
            'id': self.id,
            'employer_id': self.employer_id,
            'employer_username': self.employer.username if self.employer else None,
            'job_id': self.job_id,
            'job_title': self.job.title if self.job else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

