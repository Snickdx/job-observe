from App.database import db

class Applicant(db.Model):
    """Applicant model - represents job seekers who apply to jobs"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    
    # Relationships
    user = db.relationship('User', backref='applicant_profile', uselist=False)
    
    def __init__(self, user_id):
        self.user_id = user_id
    
    def get_json(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None
        }
    
    def apply_to_job(self, job):
        """Apply to a job - triggers observer pattern for notifications
        
        Args:
            job: Job object to apply to
            
        Returns:
            tuple: (Application object, None) on success, (None, error_message) on failure
        """
        from App.models import Application
        
        if not job:
            return None, "Job not found"
        
        # Check if already applied
        existing = db.session.scalar(
            db.select(Application).filter_by(job_id=job.id, applicant_id=self.user_id)
        )
        if existing:
            return None, "Already applied to this job"
        
        # Create application
        application = Application(job_id=job.id, applicant_id=self.user_id)
        db.session.add(application)
        db.session.commit()
        
        # Notify subscribers using Application's notify method
        # This will automatically notify all subscribers (including job owner)
        application.notify()
        
        return application, None
    
    def get_applications(self):
        """Get all applications by this applicant"""
        from App.models import Application
        return db.session.scalars(
            db.select(Application).filter_by(applicant_id=self.user_id)
        ).all()
    

