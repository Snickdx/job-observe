from flask import Blueprint, jsonify, request
from App.controllers import (
    get_notifications_by_employer_json,
    get_unread_notifications_by_employer_json,
    mark_notification_as_read,
    mark_all_notifications_as_read,
    get_notification
)

notification_views = Blueprint('notification_views', __name__, template_folder='../templates')

@notification_views.route('/api/notifications/employer/<int:employer_id>', methods=['GET'])
def get_employer_notifications_action(employer_id):
    """Get all notifications for an employer"""
    notifications = get_notifications_by_employer_json(employer_id)
    return jsonify(notifications)

@notification_views.route('/api/notifications/employer/<int:employer_id>/unread', methods=['GET'])
def get_unread_notifications_action(employer_id):
    """Get unread notifications for an employer"""
    notifications = get_unread_notifications_by_employer_json(employer_id)
    return jsonify(notifications)

@notification_views.route('/api/notifications/<int:notification_id>/read', methods=['PUT'])
def mark_notification_read_action(notification_id):
    """Mark a notification as read"""
    notification = mark_notification_as_read(notification_id)
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    return jsonify(notification.get_json())

@notification_views.route('/api/notifications/employer/<int:employer_id>/read-all', methods=['PUT'])
def mark_all_read_action(employer_id):
    """Mark all notifications as read for an employer"""
    count = mark_all_notifications_as_read(employer_id)
    return jsonify({'message': f'{count} notifications marked as read'})

@notification_views.route('/api/notifications/<int:notification_id>', methods=['GET'])
def get_notification_action(notification_id):
    """Get a specific notification"""
    notification = get_notification(notification_id)
    if not notification:
        return jsonify({'error': 'Notification not found'}), 404
    return jsonify(notification.get_json())

