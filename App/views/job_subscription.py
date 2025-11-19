from flask import Blueprint, jsonify, request
from App.controllers import (
    subscribe_to_job,
    unsubscribe_from_job,
    get_subscriptions_by_employer_json,
    get_subscribers_by_job_json,
    is_subscribed
)

subscription_views = Blueprint('subscription_views', __name__, template_folder='../templates')

@subscription_views.route('/api/jobs/<int:job_id>/subscribe', methods=['POST'])
def subscribe_to_job_action(job_id):
    """Subscribe an employer to a job"""
    data = request.json
    if not data or not data.get('employer_id'):
        return jsonify({'error': 'Missing required field: employer_id'}), 400
    
    subscription, error = subscribe_to_job(data['employer_id'], job_id)
    if error:
        return jsonify({'error': error}), 400
    
    return jsonify(subscription.get_json()), 201

@subscription_views.route('/api/jobs/<int:job_id>/unsubscribe', methods=['POST'])
def unsubscribe_from_job_action(job_id):
    """Unsubscribe an employer from a job"""
    data = request.json
    if not data or not data.get('employer_id'):
        return jsonify({'error': 'Missing required field: employer_id'}), 400
    
    subscription, error = unsubscribe_from_job(data['employer_id'], job_id)
    if error:
        return jsonify({'error': error}), 404
    
    return jsonify({'message': 'Successfully unsubscribed'})

@subscription_views.route('/api/subscriptions/employer/<int:employer_id>', methods=['GET'])
def get_employer_subscriptions_action(employer_id):
    """Get all jobs an employer is subscribed to"""
    subscriptions = get_subscriptions_by_employer_json(employer_id)
    return jsonify(subscriptions)

@subscription_views.route('/api/jobs/<int:job_id>/subscribers', methods=['GET'])
def get_job_subscribers_action(job_id):
    """Get all employers subscribed to a job"""
    subscribers = get_subscribers_by_job_json(job_id)
    return jsonify(subscribers)

@subscription_views.route('/api/jobs/<int:job_id>/is-subscribed/<int:employer_id>', methods=['GET'])
def check_subscription_action(job_id, employer_id):
    """Check if an employer is subscribed to a job"""
    subscribed = is_subscribed(employer_id, job_id)
    return jsonify({'subscribed': subscribed})

