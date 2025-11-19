from App.models import Job, Application, User, Employer
from App.database import db

def create_job(title, description, employer_id):
    """Create a new job posting using Employer model method
    
    Controller resolves IDs to objects and passes objects to model methods.
    """
    # Resolve ID to object
    user = db.session.get(User, employer_id)
    if not user:
        return None
    
    # Get or create employer profile
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    
    if not employer_profile:
        # Create employer profile if it doesn't exist
        employer_profile = Employer(user_id=employer_id)
        db.session.add(employer_profile)
        db.session.commit()
    
    # Pass parameters to model method (create_job doesn't need object, just title/description)
    return employer_profile.create_job(title, description)

def get_job(id):
    """Get a job by ID"""
    return db.session.get(Job, id)

def get_all_jobs():
    """Get all jobs"""
    return db.session.scalars(db.select(Job)).all()

def get_all_jobs_json():
    """Get all jobs as JSON"""
    jobs = get_all_jobs()
    if not jobs:
        return []
    return [job.get_json() for job in jobs]

def get_jobs_by_employer(employer_id):
    """Get all jobs posted by an employer"""
    # Resolve ID to object and use model method
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    if not employer_profile:
        return []
    return employer_profile.get_jobs()

def get_jobs_by_employer_json(employer_id):
    """Get all jobs posted by an employer as JSON"""
    jobs = get_jobs_by_employer(employer_id)
    if not jobs:
        return []
    return [job.get_json() for job in jobs]

def get_applicants_for_job(job_id):
    """Get all applicants for a specific job"""
    # Resolve ID to object
    job = db.session.get(Job, job_id)
    if not job:
        return []
    
    applications = db.session.scalars(
        db.select(Application).filter_by(job_id=job.id)
    ).all()
    return [app.applicant for app in applications]

def get_applicants_for_job_json(job_id):
    """Get all applicants for a specific job as JSON"""
    # Resolve ID to object
    job = db.session.get(Job, job_id)
    if not job:
        return []
    
    applications = db.session.scalars(
        db.select(Application).filter_by(job_id=job.id)
    ).all()
    if not applications:
        return []
    return [app.get_json() for app in applications]

