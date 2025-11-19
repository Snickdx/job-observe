import click, pytest, sys
from flask.cli import with_appcontext, AppGroup

from App.database import db, get_migrate
from App.models import User, Job, Application
from App.main import create_app
from App.controllers import ( 
    create_user, get_all_users_json, get_all_users, initialize,
    create_job, get_all_jobs_json, get_jobs_by_employer_json,
    get_applicants_for_job_json, apply_to_job, get_applications_by_applicant_json,
    get_job, get_user,
    get_notifications_by_employer_json, get_unread_notifications_by_employer_json,
    mark_notification_as_read, mark_all_notifications_as_read,
    subscribe_to_job, unsubscribe_from_job, get_subscriptions_by_employer_json,
    get_subscribers_by_job_json, is_subscribed
)


# This commands file allow you to create convenient CLI commands for testing controllers

app = create_app()
migrate = get_migrate(app)

# This command creates and initializes the database
@app.cli.command("init", help="Creates and initializes the database")
def init():
    initialize()
    print('database intialized')

'''
User Commands
'''

# Commands can be organized using groups

# create a group, it would be the first argument of the comand
# eg : flask user <command>
user_cli = AppGroup('user', help='User object commands') 

# Then define the command and any parameters and annotate it with the group (@)
@user_cli.command("create", help="Creates a user")
@click.argument("username", default="rob")
@click.argument("password", default="robpass")
def create_user_command(username, password):
    create_user(username, password)
    print(f'{username} created!')

# this command will be : flask user create bob bobpass

@user_cli.command("list", help="Lists users in the database")
@click.argument("format", default="string")
def list_user_command(format):
    if format == 'string':
        print(get_all_users())
    else:
        print(get_all_users_json())

app.cli.add_command(user_cli) # add the group to the cli

'''
Test Commands
'''

test = AppGroup('test', help='Testing commands') 

@test.command("user", help="Run User tests")
@click.argument("type", default="all")
def user_tests_command(type):
    if type == "unit":
        sys.exit(pytest.main(["-k", "UserUnitTests"]))
    elif type == "int":
        sys.exit(pytest.main(["-k", "UserIntegrationTests"]))
    else:
        sys.exit(pytest.main(["-k", "App"]))
    

app.cli.add_command(test)

'''
Job Board Commands
'''

job_cli = AppGroup('job', help='Job object commands')

@job_cli.command("create", help="Creates a job posting")
@click.argument("title")
@click.argument("description")
@click.argument("employer_id", type=int)
def create_job_command(title, description, employer_id):
    job = create_job(title, description, employer_id)
    print(f'Job "{job.title}" created with id {job.id}!')

@job_cli.command("list", help="Lists all jobs")
@click.argument("format", default="json")
def list_jobs_command(format):
    if format == 'json':
        import json
        print(json.dumps(get_all_jobs_json(), indent=2))
    else:
        jobs = get_all_jobs_json()
        for job in jobs:
            print(f"ID: {job['id']}, Title: {job['title']}, Employer: {job['employer_username']}")

@job_cli.command("list-by-employer", help="Lists jobs by employer")
@click.argument("employer_id", type=int)
@click.argument("format", default="json")
def list_employer_jobs_command(employer_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_jobs_by_employer_json(employer_id), indent=2))
    else:
        jobs = get_jobs_by_employer_json(employer_id)
        for job in jobs:
            print(f"ID: {job['id']}, Title: {job['title']}")

@job_cli.command("applicants", help="View applicants for a job")
@click.argument("job_id", type=int)
@click.argument("format", default="json")
def view_applicants_command(job_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_applicants_for_job_json(job_id), indent=2))
    else:
        applicants = get_applicants_for_job_json(job_id)
        for app in applicants:
            print(f"Applicant: {app['applicant_username']} (ID: {app['applicant_id']})")

app.cli.add_command(job_cli)

application_cli = AppGroup('application', help='Application object commands')

@application_cli.command("apply", help="Apply to a job")
@click.argument("job_id", type=int)
@click.argument("applicant_id", type=int)
def apply_to_job_command(job_id, applicant_id):
    application, error = apply_to_job(job_id, applicant_id)
    if error:
        print(f'Error: {error}')
    else:
        print(f'Application submitted! Application ID: {application.id}')

@application_cli.command("list-by-applicant", help="List applications by applicant")
@click.argument("applicant_id", type=int)
@click.argument("format", default="json")
def list_applicant_applications_command(applicant_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_applications_by_applicant_json(applicant_id), indent=2))
    else:
        applications = get_applications_by_applicant_json(applicant_id)
        for app in applications:
            print(f"Job: {app['job_title']} (Job ID: {app['job_id']})")

app.cli.add_command(application_cli)

'''
Notification Commands
'''

notification_cli = AppGroup('notification', help='Notification object commands')

@notification_cli.command("list", help="List notifications for an employer")
@click.argument("employer_id", type=int)
@click.argument("format", default="json")
def list_notifications_command(employer_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_notifications_by_employer_json(employer_id), indent=2))
    else:
        notifications = get_notifications_by_employer_json(employer_id)
        for notif in notifications:
            status = "Read" if notif['read'] else "Unread"
            print(f"[{status}] {notif['message']} | Job: {notif['job_title']} | Applicant: {notif['applicant_username']}")

@notification_cli.command("unread", help="List unread notifications for an employer")
@click.argument("employer_id", type=int)
@click.argument("format", default="json")
def list_unread_notifications_command(employer_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_unread_notifications_by_employer_json(employer_id), indent=2))
    else:
        notifications = get_unread_notifications_by_employer_json(employer_id)
        for notif in notifications:
            print(f"[Unread] {notif['message']} | Job: {notif['job_title']} | Applicant: {notif['applicant_username']}")

app.cli.add_command(notification_cli)

'''
Subscription Commands
'''

subscription_cli = AppGroup('subscription', help='Job subscription commands')

@subscription_cli.command("subscribe", help="Subscribe an employer to a job")
@click.argument("employer_id", type=int)
@click.argument("job_id", type=int)
def subscribe_command(employer_id, job_id):
    subscription, error = subscribe_to_job(employer_id, job_id)
    if error:
        print(f'Error: {error}')
    else:
        print(f'✓ Subscribed to job "{subscription.job.title}" (Job ID: {subscription.job_id})')

@subscription_cli.command("unsubscribe", help="Unsubscribe an employer from a job")
@click.argument("employer_id", type=int)
@click.argument("job_id", type=int)
def unsubscribe_command(employer_id, job_id):
    subscription, error = unsubscribe_from_job(employer_id, job_id)
    if error:
        print(f'Error: {error}')
    else:
        print(f'✓ Unsubscribed from job (Job ID: {job_id})')

@subscription_cli.command("list-by-employer", help="List jobs an employer is subscribed to")
@click.argument("employer_id", type=int)
@click.argument("format", default="json")
def list_employer_subscriptions_command(employer_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_subscriptions_by_employer_json(employer_id), indent=2))
    else:
        subscriptions = get_subscriptions_by_employer_json(employer_id)
        for sub in subscriptions:
            print(f"Job: {sub['job_title']} (Job ID: {sub['job_id']})")

@subscription_cli.command("list-by-job", help="List employers subscribed to a job")
@click.argument("job_id", type=int)
@click.argument("format", default="json")
def list_job_subscribers_command(job_id, format):
    if format == 'json':
        import json
        print(json.dumps(get_subscribers_by_job_json(job_id), indent=2))
    else:
        subscribers = get_subscribers_by_job_json(job_id)
        for sub in subscribers:
            print(f"Employer: {sub['employer_username']} (ID: {sub['employer_id']})")

app.cli.add_command(subscription_cli)

'''
Interactive Menu
'''

def print_separator():
    print("\n" + "="*60 + "\n")

def list_users():
    """List all users and return them"""
    users = get_all_users_json()
    if not users:
        print("No users found.")
        return []
    print("\nUsers:")
    print("-" * 60)
    for user in users:
        print(f"  ID: {user['id']:3d} | Username: {user['username']}")
    return users

def list_jobs():
    """List all jobs and return them"""
    jobs = get_all_jobs_json()
    if not jobs:
        print("No jobs found.")
        return []
    print("\nJobs:")
    print("-" * 60)
    for job in jobs:
        print(f"  ID: {job['id']:3d} | {job['title']:40s} | Employer: {job['employer_username']}")
    return jobs

def select_user_id(prompt="Select user ID"):
    """List users and prompt for ID selection"""
    users = list_users()
    if not users:
        return None
    while True:
        try:
            user_id = int(input(f"\n{prompt}: "))
            if any(u['id'] == user_id for u in users):
                return user_id
            else:
                print(f"Invalid user ID. Please select from the list above.")
        except ValueError:
            print("Please enter a valid number.")
        except KeyboardInterrupt:
            return None

def select_job_id(prompt="Select job ID"):
    """List jobs and prompt for ID selection"""
    jobs = list_jobs()
    if not jobs:
        return None
    while True:
        try:
            job_id = int(input(f"\n{prompt}: "))
            if any(j['id'] == job_id for j in jobs):
                return job_id
            else:
                print(f"Invalid job ID. Please select from the list above.")
        except ValueError:
            print("Please enter a valid number.")
        except KeyboardInterrupt:
            return None

@app.cli.command("menu", help="Start interactive job board menu")
def interactive_menu():
    """Interactive menu for job board operations"""
    print_separator()
    print("Welcome to the Job Board CLI!")
    print_separator()
    
    while True:
        print("\nMain Menu:")
        print("  1. Post a Job (Employer)")
        print("  2. View All Jobs")
        print("  3. View Jobs by Employer")
        print("  4. View Applicants for a Job")
        print("  5. Apply to a Job (Job Seeker)")
        print("  6. View My Applications (Job Seeker)")
        print("  7. View Notifications (Employer)")
        print("  8. View Unread Notifications (Employer)")
        print("  9. Subscribe to Job (Watch Job)")
        print(" 10. Unsubscribe from Job")
        print(" 11. View My Subscriptions")
        print(" 12. View Job Subscribers")
        print(" 13. Create User")
        print(" 14. List All Users")
        print("  0. Exit")
        
        try:
            choice = input("\nSelect an option: ").strip()
            print_separator()
            
            if choice == "0":
                print("Goodbye!")
                break
                
            elif choice == "1":  # Post a Job
                print("Post a New Job")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                title = input("Enter job title: ").strip()
                if not title:
                    print("Job title cannot be empty.")
                    continue
                
                description = input("Enter job description: ").strip()
                if not description:
                    print("Job description cannot be empty.")
                    continue
                
                job = create_job(title, description, employer_id)
                print(f'\n✓ Job "{job.title}" created with ID {job.id}!')
                
            elif choice == "2":  # View All Jobs
                print("All Jobs")
                print("-" * 60)
                jobs = list_jobs()
                if jobs:
                    print(f"\nTotal: {len(jobs)} job(s)")
                
            elif choice == "3":  # View Jobs by Employer
                print("Jobs by Employer")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                user = get_user(employer_id)
                if user:
                    print(f"\nJobs posted by {user.username}:")
                    print("-" * 60)
                    jobs = get_jobs_by_employer_json(employer_id)
                    if not jobs:
                        print("No jobs found for this employer.")
                    else:
                        for job in jobs:
                            print(f"  ID: {job['id']:3d} | {job['title']:40s} | Applicants: {job['applications_count']}")
                
            elif choice == "4":  # View Applicants for a Job
                print("View Applicants for a Job")
                print("-" * 60)
                job_id = select_job_id("Select job ID")
                if job_id is None:
                    continue
                
                job = get_job(job_id)
                if job:
                    print(f"\nApplicants for '{job.title}':")
                    print("-" * 60)
                    applicants = get_applicants_for_job_json(job_id)
                    if not applicants:
                        print("No applicants yet.")
                    else:
                        for app in applicants:
                            print(f"  Applicant: {app['applicant_username']} (ID: {app['applicant_id']})")
                            print(f"    Applied on: {app['created_at']}")
                
            elif choice == "5":  # Apply to a Job
                print("Apply to a Job")
                print("-" * 60)
                job_id = select_job_id("Select job ID")
                if job_id is None:
                    continue
                
                applicant_id = select_user_id("Select applicant ID")
                if applicant_id is None:
                    continue
                
                application, error = apply_to_job(job_id, applicant_id)
                if error:
                    print(f'\n✗ Error: {error}')
                else:
                    print(f'\n✓ Application submitted! Application ID: {application.id}')
                
            elif choice == "6":  # View My Applications
                print("My Applications")
                print("-" * 60)
                applicant_id = select_user_id("Select applicant ID")
                if applicant_id is None:
                    continue
                
                user = get_user(applicant_id)
                if user:
                    print(f"\nApplications by {user.username}:")
                    print("-" * 60)
                    applications = get_applications_by_applicant_json(applicant_id)
                    if not applications:
                        print("No applications found.")
                    else:
                        for app in applications:
                            print(f"  Job: {app['job_title']} (Job ID: {app['job_id']})")
                            print(f"    Applied on: {app['created_at']}")
                
            elif choice == "7":  # View Notifications
                print("View Notifications (Employer)")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                user = get_user(employer_id)
                if user:
                    print(f"\nAll notifications for {user.username}:")
                    print("-" * 60)
                    notifications = get_notifications_by_employer_json(employer_id)
                    if not notifications:
                        print("No notifications found.")
                    else:
                        for notif in notifications:
                            status = "✓ Read" if notif['read'] else "○ Unread"
                            print(f"  [{status}] ID: {notif['id']:3d} | {notif['message']}")
                            print(f"    Job: {notif['job_title']} | Applicant: {notif['applicant_username']}")
                            print(f"    Date: {notif['created_at']}")
                
            elif choice == "8":  # View Unread Notifications
                print("View Unread Notifications (Employer)")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                user = get_user(employer_id)
                if user:
                    print(f"\nUnread notifications for {user.username}:")
                    print("-" * 60)
                    notifications = get_unread_notifications_by_employer_json(employer_id)
                    if not notifications:
                        print("No unread notifications.")
                    else:
                        for notif in notifications:
                            print(f"  [○ Unread] ID: {notif['id']:3d} | {notif['message']}")
                            print(f"    Job: {notif['job_title']} | Applicant: {notif['applicant_username']}")
                            print(f"    Date: {notif['created_at']}")
                        
                        mark_all = input("\nMark all as read? (y/n): ").strip().lower()
                        if mark_all == 'y':
                            count = mark_all_notifications_as_read(employer_id)
                            print(f'\n✓ {count} notification(s) marked as read!')
                
            elif choice == "9":  # Subscribe to Job
                print("Subscribe to Job (Watch Job)")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                job_id = select_job_id("Select job ID to subscribe to")
                if job_id is None:
                    continue
                
                subscription, error = subscribe_to_job(employer_id, job_id)
                if error:
                    print(f'\n✗ Error: {error}')
                else:
                    job = get_job(job_id)
                    print(f'\n✓ Successfully subscribed to job "{job.title}" (Job ID: {job_id})!')
                    print(f'  You will now receive notifications when this job receives applications.')
                
            elif choice == "10":  # Unsubscribe from Job
                print("Unsubscribe from Job")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                job_id = select_job_id("Select job ID to unsubscribe from")
                if job_id is None:
                    continue
                
                subscription, error = unsubscribe_from_job(employer_id, job_id)
                if error:
                    print(f'\n✗ Error: {error}')
                else:
                    job = get_job(job_id)
                    print(f'\n✓ Successfully unsubscribed from job "{job.title}" (Job ID: {job_id})!')
                
            elif choice == "11":  # View My Subscriptions
                print("My Subscriptions")
                print("-" * 60)
                employer_id = select_user_id("Select employer ID")
                if employer_id is None:
                    continue
                
                user = get_user(employer_id)
                if user:
                    print(f"\nJobs subscribed by {user.username}:")
                    print("-" * 60)
                    subscriptions = get_subscriptions_by_employer_json(employer_id)
                    if not subscriptions:
                        print("No subscriptions found.")
                    else:
                        for sub in subscriptions:
                            print(f"  Job: {sub['job_title']} (Job ID: {sub['job_id']})")
                            print(f"    Subscribed on: {sub['created_at']}")
                
            elif choice == "12":  # View Job Subscribers
                print("Job Subscribers")
                print("-" * 60)
                job_id = select_job_id("Select job ID")
                if job_id is None:
                    continue
                
                job = get_job(job_id)
                if job:
                    print(f"\nEmployers subscribed to '{job.title}':")
                    print("-" * 60)
                    subscribers = get_subscribers_by_job_json(job_id)
                    if not subscribers:
                        print("No subscribers found.")
                    else:
                        for sub in subscribers:
                            print(f"  Employer: {sub['employer_username']} (ID: {sub['employer_id']})")
                            print(f"    Subscribed on: {sub['created_at']}")
                
            elif choice == "13":  # Create User
                print("Create New User")
                print("-" * 60)
                username = input("Enter username: ").strip()
                if not username:
                    print("Username cannot be empty.")
                    continue
                
                password = input("Enter password: ").strip()
                if not password:
                    print("Password cannot be empty.")
                    continue
                
                try:
                    user = create_user(username, password)
                    print(f'\n✓ User "{user.username}" created with ID {user.id}!')
                except Exception as e:
                    print(f'\n✗ Error creating user: {e}')
                
            elif choice == "14":  # List All Users
                print("All Users")
                print("-" * 60)
                list_users()
                
            else:
                print("Invalid option. Please try again.")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye!")
            break
        except Exception as e:
            print(f"\n✗ An error occurred: {e}")
            import traceback
            traceback.print_exc()