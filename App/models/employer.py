from App.database import db

class Employer(db.Model):
    """Employer model - represents employers who post jobs"""
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    
    # Relationships
    user = db.relationship('User', backref='employer_profile', uselist=False)
    
    def __init__(self, user_id):
        self.user_id = user_id
    
    def get_json(self):
        return {
            'id': self.id,
            'user_id': self.user_id,
            'username': self.user.username if self.user else None
        }
    
    def create_job(self, title, description):
        """Create a new job posting"""
        from App.models import Job
        job = Job(title=title, description=description, employer_id=self.user_id)
        db.session.add(job)
        db.session.commit()
        return job
    
    def watch_application(self, job):
        """Subscribe to watch a job (receive notifications when applications are received)
        
        Args:
            job: Job object to watch
            
        Returns:
            tuple: (JobSubscription object, None) on success, (None, error_message) on failure
        """
        from App.models import JobSubscription
        
        if not job:
            return None, "Job not found"
        
        # Check if already subscribed
        existing = db.session.scalar(
            db.select(JobSubscription).filter_by(employer_id=self.user_id, job_id=job.id)
        )
        if existing:
            return None, "Already subscribed to this job"
        
        subscription = JobSubscription(employer_id=self.user_id, job_id=job.id)
        db.session.add(subscription)
        db.session.commit()
        return subscription, None
    
    def unwatch_application(self, job):
        """Unsubscribe from watching a job
        
        Args:
            job: Job object to unwatch
            
        Returns:
            tuple: (JobSubscription object, None) on success, (None, error_message) on failure
        """
        from App.models import JobSubscription
        
        if not job:
            return None, "Job not found"
        
        subscription = db.session.scalar(
            db.select(JobSubscription).filter_by(employer_id=self.user_id, job_id=job.id)
        )
        if not subscription:
            return None, "Subscription not found"
        
        db.session.delete(subscription)
        db.session.commit()
        return subscription, None
    
    def get_watched_jobs(self):
        """Get all jobs this employer is watching"""
        from App.models import JobSubscription
        return db.session.scalars(
            db.select(JobSubscription).filter_by(employer_id=self.user_id)
        ).all()
    
    def get_jobs(self):
        """Get all jobs posted by this employer"""
        from App.models import Job
        return db.session.scalars(
            db.select(Job).filter_by(employer_id=self.user_id)
        ).all()
    
    def get_notifications(self, unread_only=False):
        """Get notifications for this employer"""
        from App.models import Notification
        query = db.select(Notification).filter_by(employer_id=self.user_id)
        if unread_only:
            query = query.filter_by(read=False)
        return db.session.scalars(query.order_by(Notification.created_at.desc())).all()
    

