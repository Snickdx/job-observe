from App.models import JobSubscription, Job, User, Employer
from App.database import db

def subscribe_to_job(employer_id, job_id):
    """Subscribe an employer to a job using Employer model method
    
    Controller resolves IDs to objects and passes objects to model methods.
    """
    # Resolve IDs to objects
    job = db.session.get(Job, job_id)
    if not job:
        return None, "Job not found"
    
    # Get or create employer profile
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    
    if not employer_profile:
        # Create employer profile if it doesn't exist
        employer_profile = Employer(user_id=employer_id)
        db.session.add(employer_profile)
        db.session.commit()
    
    # Pass objects to model method
    return employer_profile.watch_application(job)

def unsubscribe_from_job(employer_id, job_id):
    """Unsubscribe an employer from a job using Employer model method
    
    Controller resolves IDs to objects and passes objects to model methods.
    """
    # Resolve IDs to objects
    job = db.session.get(Job, job_id)
    if not job:
        return None, "Job not found"
    
    # Get employer profile
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    
    if not employer_profile:
        return None, "Employer profile not found"
    
    # Pass objects to model method
    return employer_profile.unwatch_application(job)

def get_subscriptions_by_employer(employer_id):
    """Get all jobs an employer is subscribed to
    
    Controller resolves ID to object and uses model method.
    """
    # Resolve ID to object
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    if not employer_profile:
        return []
    
    # Use model method
    return employer_profile.get_watched_jobs()

def get_subscriptions_by_employer_json(employer_id):
    """Get all jobs an employer is subscribed to as JSON"""
    subscriptions = get_subscriptions_by_employer(employer_id)
    if not subscriptions:
        return []
    return [sub.get_json() for sub in subscriptions]

def get_subscribers_by_job(job_id):
    """Get all employers subscribed to a job
    
    Controller resolves ID to object.
    """
    # Resolve ID to object
    job = db.session.get(Job, job_id)
    if not job:
        return []
    
    return db.session.scalars(
        db.select(JobSubscription).filter_by(job_id=job.id)
    ).all()

def get_subscribers_by_job_json(job_id):
    """Get all employers subscribed to a job as JSON"""
    subscribers = get_subscribers_by_job(job_id)
    if not subscribers:
        return []
    return [sub.get_json() for sub in subscribers]

def is_subscribed(employer_id, job_id):
    """Check if an employer is subscribed to a job
    
    Controller resolves IDs to objects.
    """
    # Resolve IDs to objects
    job = db.session.get(Job, job_id)
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    
    if not job or not employer_profile:
        return False
    
    subscription = db.session.scalar(
        db.select(JobSubscription).filter_by(employer_id=employer_profile.user_id, job_id=job.id)
    )
    return subscription is not None

def get_subscription(id):
    """Get a subscription by ID"""
    return db.session.get(JobSubscription, id)

