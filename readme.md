# Job Board Application - Notification System Implementation

A Flask-based job board application with an encapsulated notification system. When job seekers apply to jobs, employers (including subscribers who are "watching" jobs) are automatically notified through a decoupled, extensible notification system.

## Table of Contents

- [Overview](#overview)
- [Architecture & Class Diagram](#architecture--class-diagram)
- [Notification System Implementation](#notification-system-implementation)
- [Benefits of the Pattern](#benefits-of-the-pattern)
- [Usage Examples](#usage-examples)
- [Setup & Installation](#setup--installation)

## Overview

This application implements a job board where:
- **Employers** can post jobs and subscribe to watch other employers' jobs
- **Job Seekers** can apply to jobs
- **Notification System** automatically notifies all relevant employers when applications are received
- The system uses **encapsulated notification logic** to decouple application creation from notification logic

### Key Features

- Job posting and management
- Application submission
- Job subscription system (multiple employers can watch the same job)
- Automatic notifications via encapsulated notification system
- Notification history with read/unread status
- Interactive CLI menu
- RESTful API endpoints

## Architecture & Class Diagram

The following Mermaid diagram illustrates the class structure and relationships:

```mermaid
classDiagram
    %% SQLAlchemy Models (inherit from db.Model)
    class User {
        +int id
        +string username
        +string password
        +get_json()
        +set_password()
        +check_password()
    }
    
    class Employer {
        +int id
        +int user_id
        +create_job(title, description)
        +watch_application(job)
        +unwatch_application(job)
        +get_jobs()
        +get_watched_jobs()
        +get_notifications(unread_only)
        +get_json()
    }
    
    class Applicant {
        +int id
        +int user_id
        +apply_to_job(job)
        +get_applications()
        +get_json()
    }
    
    class Job {
        +int id
        +string title
        +string description
        +int employer_id
        +datetime created_at
        +get_json()
    }
    
    class Application {
        +int id
        +int job_id
        +int applicant_id
        +datetime created_at
        +get_json()
        +notify()
    }
    
    class Notification {
        +int id
        +int employer_id
        +int job_id
        +int application_id
        +string message
        +bool read
        +datetime created_at
        +get_json()
        +mark_as_read()
    }
    
    class JobSubscription {
        +int id
        +int employer_id
        +int job_id
        +datetime created_at
        +get_json()
    }
    
    %% Relationships
    User "1" --> "1" Employer : has profile
    User "1" --> "1" Applicant : has profile
    User "1" --> "*" Job : posts
    User "1" --> "*" Application : submits
    User "1" --> "*" Notification : receives
    User "1" --> "*" JobSubscription : subscribes
    
    Employer "1" --> "*" Job : creates
    Employer "1" --> "*" JobSubscription : watches
    
    Applicant "1" --> "*" Application : submits
    
    Job "1" --> "*" Application : receives
    Job "1" --> "*" Notification : generates
    Job "1" --> "*" JobSubscription : has subscribers
    
    Application "1" --> "*" Notification : creates via notify()
    
    %% SQLAlchemy Model Inheritance
    User --|> db.Model : inherits
    Employer --|> db.Model : inherits
    Applicant --|> db.Model : inherits
    Job --|> db.Model : inherits
    Application --|> db.Model : inherits
    Notification --|> db.Model : inherits
    JobSubscription --|> db.Model : inherits
```

### SQLAlchemy Models

The following classes inherit from `db.Model` (SQLAlchemy):
- `User` - Base user model for authentication (username, password)
- `Employer` - Represents employers who post jobs and watch applications
  - Methods: `create_job()`, `watch_application()`, `unwatch_application()`, `get_notifications()`
- `Applicant` - Represents job seekers who apply to jobs
  - Methods: `apply_to_job()`, `get_applications()`
- `Job` - Represents job postings
- `Application` - Represents job applications
  - Methods: `notify()` - Creates notifications for all subscribers
- `Notification` - Stores notification history
- `JobSubscription` - Tracks which employers watch which jobs

### Architecture Pattern

The application follows a **layered architecture** with clear separation of concerns:

1. **Models Layer**: Domain objects with business logic methods that operate on objects
2. **Controllers Layer**: Resolves IDs to objects and delegates to model methods
3. **Views Layer**: Handles HTTP requests/responses and calls controllers

**Key Principle**: Controllers resolve IDs to objects, models work with domain objects.

## Notification System Implementation

### Design Approach

The notification system uses **encapsulation** to decouple application creation from notification logic:

1. **Application Model**: Contains the `notify()` method that handles all notification creation
2. **Encapsulation**: Notification logic is encapsulated within the `Application` model
3. **Extensibility**: New notification types can be added by extending `Application.notify()`

### Integration with Application Creation

The notification system is integrated directly into the `Application` model:

```python
# App/models/applicant.py
class Applicant(db.Model):
    def apply_to_job(self, job):
        """Apply to a job - triggers notification system
        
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

# App/models/application.py
class Application(db.Model):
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
```

### Controller Layer Pattern

Controllers resolve IDs to objects and pass objects to model methods:

```python
# App/controllers/application.py
def apply_to_job(job_id, applicant_id):
    """Controller resolves IDs to objects and delegates to model"""
    # Resolve IDs to objects
    job = db.session.get(Job, job_id)
    if not job:
        return None, "Job not found"
    
    # Get or create applicant profile
    applicant_profile = db.session.scalar(
        db.select(Applicant).filter_by(user_id=applicant_id)
    )
    if not applicant_profile:
        applicant_profile = Applicant(user_id=applicant_id)
        db.session.add(applicant_profile)
        db.session.commit()
    
    # Pass objects to model method
    return applicant_profile.apply_to_job(job)  # Model receives Job object
```

## Benefits of the Design

### Without Encapsulation (Tightly Coupled)

**Problem**: Application creation logic is tightly coupled with notification logic. Adding new notification types requires modifying the application creation code.

```python
# ❌ WITHOUT ENCAPSULATION - Tightly Coupled
def apply_to_job(job_id, applicant_id):
    # ... validation ...
    
    application = Application(job_id=job_id, applicant_id=applicant_id)
    db.session.add(application)
    db.session.commit()
    
    # ❌ Notification logic directly embedded
    job = db.session.get(Job, job_id)
    applicant = db.session.get(User, applicant_id)
    
    # Create notification for job owner
    notification = Notification(
        employer_id=job.employer_id,
        job_id=job_id,
        application_id=application.id,
        message=f"New application from {applicant.username}"
    )
    db.session.add(notification)
    
    # ❌ What if we want to add email notifications?
    # We'd have to modify this function again!
    # send_email_notification(job.employer_id, application)
    
    # ❌ What if we want to add SMS notifications?
    # We'd have to modify this function again!
    # send_sms_notification(job.employer_id, application)
    
    db.session.commit()
    return application, None
```

**Issues**:
- Violates Single Responsibility Principle
- Hard to extend (need to modify existing code)
- Difficult to test notification logic separately
- Tight coupling makes code harder to maintain

### With Encapsulation (Loosely Coupled)

**Solution**: Application creation and notification logic are decoupled through encapsulation. New notification types can be added by extending the `Application.notify()` method without modifying the application creation code.

```python
# ✅ WITH ENCAPSULATED NOTIFICATION - Loosely Coupled
# Controller Layer
def apply_to_job(job_id, applicant_id):
    # Controller resolves IDs to objects
    job = db.session.get(Job, job_id)
    applicant = db.session.get(Applicant, applicant_id)
    
    # Delegate to model method (passes objects, not IDs)
    return applicant.apply_to_job(job)

# Model Layer
class Applicant(db.Model):
    def apply_to_job(self, job):  # Receives Job object
        application = Application(job_id=job.id, applicant_id=self.user_id)
        db.session.add(application)
        db.session.commit()
        
        # ✅ Notification logic encapsulated in Application model
        application.notify()  # Model handles its own notifications
        
        return application, None

# ✅ Adding new notification types is easy!
# Just extend Application.notify() or add observers
# No changes needed to Applicant.apply_to_job()!
```

**Benefits**:
- ✅ **Separation of Concerns**: 
  - Controllers handle ID resolution and object retrieval
  - Models contain business logic and work with domain objects
  - Application model encapsulates notification logic
- ✅ **Encapsulation**: `Application.notify()` handles all notification creation
- ✅ **Object-Oriented Design**: Methods receive objects, not primitive IDs
- ✅ **Open/Closed Principle**: Open for extension, closed for modification
- ✅ **Easy to Extend**: Add new notification types by extending `Application.notify()`
- ✅ **Testable**: Models can be tested with mock objects
- ✅ **Type Safety**: Methods receive typed objects instead of raw IDs
- ✅ **Maintainable**: Clear responsibility boundaries between layers

### Real-World Example: Adding Email Notifications

```python
# ✅ Easy to add new notification type by extending Application.notify()
# App/models/application.py
class Application(db.Model):
    def notify(self):
        """Notify all subscribers (including job owner) about this application."""
        # ... existing notification creation code ...
        
        # ✅ Add email notifications without changing apply_to_job()
        for employer_id in employer_ids:
            # Create database notification
            notification = create_notification(...)
            notifications.append(notification)
            
            # ✅ New: Send email notification
            send_email_notification(employer_id, job, self)
        
        return notifications

# ✅ Applicant.apply_to_job() doesn't need any changes!
# All notification logic is encapsulated in Application.notify()
```

## Usage Examples

### CLI Usage

#### Interactive Menu

Start the interactive menu:

```bash
flask menu
```

**Menu Options:**
1. Post a Job (Employer)
2. View All Jobs
3. View Jobs by Employer
4. View Applicants for a Job
5. Apply to a Job (Job Seeker)
6. View My Applications (Job Seeker)
7. View Notifications (Employer)
8. View Unread Notifications (Employer)
9. Subscribe to Job (Watch Job)
10. Unsubscribe from Job
11. View My Subscriptions
12. View Job Subscribers
13. Create User
14. List All Users

#### Command Line Examples

**Initialize Database:**
```bash
flask init
```

**Create Users:**
```bash
flask user create techcorp techpass
flask user create alice alicepass
```

**Post a Job:**
```bash
flask job create "Software Engineer" "Looking for Python developer" 1
```

**Apply to a Job:**
```bash
flask application apply 1 2
# This triggers the notification system - notifications are automatically created!
```

**Subscribe to a Job:**
```bash
flask subscription subscribe 3 1
# Employer ID 3 subscribes to Job ID 1
```

**View Notifications:**
```bash
flask notification list 1
flask notification unread 1
```

**View Subscriptions:**
```bash
flask subscription list-by-employer 1
flask subscription list-by-job 1
```

### API Usage

#### Apply to a Job (Triggers Observer Pattern)

```bash
# POST /api/jobs/1/apply
curl -X POST http://localhost:5000/api/jobs/1/apply \
  -H "Content-Type: application/json" \
  -d '{"applicant_id": 2}'

# Response: Application created
# Notification system automatically:
# 1. Notifies job owner
# 2. Notifies all subscribers
# 3. Creates notification records
```

#### Subscribe to a Job

```bash
# POST /api/jobs/1/subscribe
curl -X POST http://localhost:5000/api/jobs/1/subscribe \
  -H "Content-Type: application/json" \
  -d '{"employer_id": 3}'
```

#### View Notifications

```bash
# GET /api/notifications/employer/1
curl http://localhost:5000/api/notifications/employer/1

# GET /api/notifications/employer/1/unread
curl http://localhost:5000/api/notifications/employer/1/unread
```

### Complete Workflow Example

```bash
# 1. Initialize database
flask init

# 2. Create employers
flask user create techcorp techpass
flask user create startupco startuppass

# 3. Create job seeker
flask user create alice alicepass

# 4. Post a job (as techcorp, ID=1)
flask job create "Software Engineer" "Python developer needed" 1

# 5. Subscribe to job (startupco watches techcorp's job)
flask subscription subscribe 2 1

# 6. Apply to job (alice applies, ID=3)
flask application apply 1 3

# 7. Check notifications
# techcorp (job owner) receives notification
flask notification list 1

# startupco (subscriber) also receives notification
flask notification list 2

# 8. View unread notifications
flask notification unread 1
flask notification unread 2
```

## Setup & Installation

### Prerequisites

- Python 3.8+
- pip

### Installation

1. **Clone the repository:**
```bash
git clone <repository-url>
cd job-observe
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Initialize the database:**
```bash
flask init
```

4. **Run the application:**
```bash
# Development
flask run

# Production
gunicorn wsgi:app
```

### Database Migrations

If you modify models, run migrations:

```bash
flask db init
flask db migrate -m "Description of changes"
flask db upgrade
```

## Architecture Benefits Summary

The refactored architecture provides:

1. **Layered Architecture**: Clear separation between Controllers (ID resolution) and Models (business logic)
2. **Object-Oriented Design**: Models work with domain objects, not primitive IDs
3. **Encapsulation**: Business logic (like notifications) is encapsulated in model methods
4. **Separation of Concerns**: 
   - Controllers: Resolve IDs → Objects, handle HTTP concerns
   - Models: Business logic, work with domain objects
   - Views: HTTP request/response handling
5. **Type Safety**: Methods receive typed objects instead of raw IDs
6. **Testability**: Models can be tested with mock objects independently
7. **Maintainability**: Clear responsibility boundaries make code easier to understand and modify
8. **Extensibility**: Easy to add new features by extending model methods

### Key Design Patterns Used

- **Encapsulation**: Notification logic is encapsulated in the `Application` model
- **Repository Pattern**: Controllers act as repositories, resolving IDs to objects
- **Domain Model Pattern**: Models contain business logic and relationships
- **Layered Architecture**: Clear separation between presentation, business, and data layers

This design makes the codebase more robust, maintainable, and follows SOLID principles.
