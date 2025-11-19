from App.models import Notification
from App.database import db

def create_notification(employer_id, job_id, application_id, message):
    """Create a new notification"""
    notification = Notification(
        employer_id=employer_id,
        job_id=job_id,
        application_id=application_id,
        message=message
    )
    db.session.add(notification)
    db.session.commit()
    return notification

def get_notifications_by_employer(employer_id):
    """Get all notifications for an employer
    
    Controller resolves ID to object and uses model method.
    """
    from App.models import Employer
    
    # Resolve ID to object
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    if not employer_profile:
        return []
    
    # Use model method
    return employer_profile.get_notifications(unread_only=False)

def get_notifications_by_employer_json(employer_id):
    """Get all notifications for an employer as JSON"""
    notifications = get_notifications_by_employer(employer_id)
    if not notifications:
        return []
    return [notif.get_json() for notif in notifications]

def get_unread_notifications_by_employer(employer_id):
    """Get unread notifications for an employer
    
    Controller resolves ID to object and uses model method.
    """
    from App.models import Employer
    
    # Resolve ID to object
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    if not employer_profile:
        return []
    
    # Use model method
    return employer_profile.get_notifications(unread_only=True)

def get_unread_notifications_by_employer_json(employer_id):
    """Get unread notifications for an employer as JSON"""
    notifications = get_unread_notifications_by_employer(employer_id)
    if not notifications:
        return []
    return [notif.get_json() for notif in notifications]

def mark_notification_as_read(notification_id):
    """Mark a notification as read
    
    Controller resolves ID to object and uses model method.
    """
    notification = db.session.get(Notification, notification_id)
    if notification:
        notification.mark_as_read()
        return notification
    return None

def mark_all_notifications_as_read(employer_id):
    """Mark all notifications as read for an employer
    
    Controller resolves ID to object and uses model methods.
    """
    from App.models import Employer
    
    # Resolve ID to object
    employer_profile = db.session.scalar(
        db.select(Employer).filter_by(user_id=employer_id)
    )
    if not employer_profile:
        return 0
    
    # Get unread notifications using model method
    notifications = employer_profile.get_notifications(unread_only=True)
    count = 0
    for notification in notifications:
        notification.mark_as_read()
        count += 1
    
    return count

def get_notification(id):
    """Get a notification by ID"""
    return db.session.get(Notification, id)

