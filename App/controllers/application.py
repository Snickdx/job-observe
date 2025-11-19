from App.models import Application, Applicant, User, Job
from App.database import db

def apply_to_job(job_id, applicant_id):
    """Apply to a job using Applicant model method
    
    Controller resolves IDs to objects and passes objects to model methods.
    """
    # Resolve IDs to objects
    job = db.session.get(Job, job_id)
    if not job:
        return None, "Job not found"
    
    # Get or create applicant profile
    applicant_profile = db.session.scalar(
        db.select(Applicant).filter_by(user_id=applicant_id)
    )
    
    if not applicant_profile:
        # Create applicant profile if it doesn't exist
        applicant_profile = Applicant(user_id=applicant_id)
        db.session.add(applicant_profile)
        db.session.commit()
    
    # Pass objects to model method
    return applicant_profile.apply_to_job(job)

def get_application(id):
    """Get an application by ID"""
    return db.session.get(Application, id)

def get_all_applications():
    """Get all applications"""
    return db.session.scalars(db.select(Application)).all()

def get_all_applications_json():
    """Get all applications as JSON"""
    applications = get_all_applications()
    if not applications:
        return []
    return [app.get_json() for app in applications]

def get_applications_by_applicant(applicant_id):
    """Get all applications by a specific applicant
    
    Controller resolves ID to object and uses model method.
    """
    # Resolve ID to object
    applicant_profile = db.session.scalar(
        db.select(Applicant).filter_by(user_id=applicant_id)
    )
    if not applicant_profile:
        return []
    
    # Use model method
    return applicant_profile.get_applications()

def get_applications_by_applicant_json(applicant_id):
    """Get all applications by a specific applicant as JSON"""
    applications = get_applications_by_applicant(applicant_id)
    if not applications:
        return []
    return [app.get_json() for app in applications]

