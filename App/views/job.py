from flask import Blueprint, jsonify, request
from App.controllers import (
    create_job,
    get_all_jobs_json,
    get_job,
    get_jobs_by_employer_json,
    get_applicants_for_job_json,
    apply_to_job,
    get_applications_by_applicant_json
)

job_views = Blueprint('job_views', __name__, template_folder='../templates')

@job_views.route('/api/jobs', methods=['GET'])
def get_jobs_action():
    """Get all jobs"""
    jobs = get_all_jobs_json()
    return jsonify(jobs)

@job_views.route('/api/jobs', methods=['POST'])
def create_job_action():
    """Create a new job posting"""
    data = request.json
    if not data or not data.get('title') or not data.get('description') or not data.get('employer_id'):
        return jsonify({'error': 'Missing required fields: title, description, employer_id'}), 400
    
    job = create_job(
        title=data['title'],
        description=data['description'],
        employer_id=data['employer_id']
    )
    return jsonify(job.get_json()), 201

@job_views.route('/api/jobs/<int:job_id>', methods=['GET'])
def get_job_action(job_id):
    """Get a specific job"""
    job = get_job(job_id)
    if not job:
        return jsonify({'error': 'Job not found'}), 404
    return jsonify(job.get_json())

@job_views.route('/api/jobs/employer/<int:employer_id>', methods=['GET'])
def get_employer_jobs_action(employer_id):
    """Get all jobs posted by an employer"""
    jobs = get_jobs_by_employer_json(employer_id)
    return jsonify(jobs)

@job_views.route('/api/jobs/<int:job_id>/applicants', methods=['GET'])
def get_job_applicants_action(job_id):
    """Get all applicants for a specific job"""
    applicants = get_applicants_for_job_json(job_id)
    return jsonify(applicants)

@job_views.route('/api/jobs/<int:job_id>/apply', methods=['POST'])
def apply_to_job_action(job_id):
    """Apply to a job"""
    data = request.json
    if not data or not data.get('applicant_id'):
        return jsonify({'error': 'Missing required field: applicant_id'}), 400
    
    application, error = apply_to_job(job_id, data['applicant_id'])
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify(application.get_json()), 201

@job_views.route('/api/applications/applicant/<int:applicant_id>', methods=['GET'])
def get_applicant_applications_action(applicant_id):
    """Get all applications by a specific applicant"""
    applications = get_applications_by_applicant_json(applicant_id)
    return jsonify(applications)

