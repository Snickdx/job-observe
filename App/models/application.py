from App.database import db

class Application(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    applicant_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    created_at = db.Column(db.DateTime, server_default=db.func.now())
    
    # Relationships
    applicant = db.relationship('User', backref='applications')
    
    # Ensure one application per user per job
    __table_args__ = (db.UniqueConstraint('job_id', 'applicant_id', name='unique_job_applicant'),)
    
    def __init__(self, job_id, applicant_id):
        self.job_id = job_id
        self.applicant_id = applicant_id
    
    def get_json(self):
        return {
            'id': self.id,
            'job_id': self.job_id,
            'job_title': self.job.title if self.job else None,
            'applicant_id': self.applicant_id,
            'applicant_username': self.applicant.username if self.applicant else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def notify(self):
        """Notify all subscribers (including job owner) about this application.
        Creates notification records for all employers who should be notified:
        - The job owner (always notified)
        - All employers subscribed to watch this job
        
        Returns a list of created Notification objects.
        """
        from App.models import Job, JobSubscription, Notification, User
        from App.controllers.notification import create_notification
        
        # Get the job
        job = db.session.get(Job, self.job_id)
        if not job:
            return []
        
        # Get applicant info
        applicant_user = db.session.get(User, self.applicant_id)
        applicant_name = applicant_user.username if applicant_user else "Unknown"
        
        # Get all subscribers for this job
        subscriptions = db.session.scalars(
            db.select(JobSubscription).filter_by(job_id=job.id)
        ).all()
        
        # Collect all employer IDs to notify (subscribers + job owner)
        employer_ids = set()
        
        # Add job owner
        employer_ids.add(job.employer_id)
        
        # Add all subscribers
        for subscription in subscriptions:
            employer_ids.add(subscription.employer_id)
        
        # Create notification message
        message = f"New application received for '{job.title}' from {applicant_name}"
        
        # Create notifications for all subscribers
        notifications = []
        for employer_id in employer_ids:
            notification = create_notification(
                employer_id=employer_id,
                job_id=job.id,
                application_id=self.id,
                message=message
            )
            notifications.append(notification)
        
        return notifications

