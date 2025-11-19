from .user import create_user
from .job import create_job
from .application import apply_to_job
from App.database import db


def initialize():
    db.drop_all()
    db.create_all()
    
    # Create employers
    employer1 = create_user('techcorp', 'techpass')
    employer2 = create_user('startupco', 'startuppass')
    employer3 = create_user('bigtech', 'bigpass')
    
    # Create job seekers/applicants
    applicant1 = create_user('alice', 'alicepass')
    applicant2 = create_user('bob', 'bobpass')
    applicant3 = create_user('charlie', 'charpass')
    applicant4 = create_user('diana', 'dianapass')
    
    # Create jobs
    job1 = create_job(
        'Software Engineer',
        'Looking for an experienced Python developer to join our team. Must have 3+ years of experience with Flask and REST APIs.',
        employer1.id
    )
    
    job2 = create_job(
        'Frontend Developer',
        'Seeking a React developer to build modern web applications. Experience with TypeScript and Redux preferred.',
        employer1.id
    )
    
    job3 = create_job(
        'DevOps Engineer',
        'Need a DevOps engineer to manage our cloud infrastructure. AWS, Docker, and Kubernetes experience required.',
        employer2.id
    )
    
    job4 = create_job(
        'Data Scientist',
        'Looking for a data scientist with machine learning experience. Python, pandas, and scikit-learn required.',
        employer2.id
    )
    
    job5 = create_job(
        'Full Stack Developer',
        'Full stack developer needed for our growing startup. Node.js, React, and PostgreSQL experience preferred.',
        employer3.id
    )
    
    # Create applications (job seekers applying to jobs)
    apply_to_job(job1.id, applicant1.id)  # alice applies to Software Engineer
    apply_to_job(job1.id, applicant2.id)  # bob applies to Software Engineer
    apply_to_job(job1.id, applicant3.id)  # charlie applies to Software Engineer
    
    apply_to_job(job2.id, applicant1.id)  # alice applies to Frontend Developer
    apply_to_job(job2.id, applicant4.id)  # diana applies to Frontend Developer
    
    apply_to_job(job3.id, applicant2.id)  # bob applies to DevOps Engineer
    apply_to_job(job3.id, applicant3.id)  # charlie applies to DevOps Engineer
    
    apply_to_job(job4.id, applicant1.id)  # alice applies to Data Scientist
    apply_to_job(job4.id, applicant4.id)  # diana applies to Data Scientist
    
    apply_to_job(job5.id, applicant2.id)  # bob applies to Full Stack Developer
    apply_to_job(job5.id, applicant3.id)  # charlie applies to Full Stack Developer
    apply_to_job(job5.id, applicant4.id)  # diana applies to Full Stack Developer
    
    print('Database initialized with:')
    print(f'  - 3 employers: techcorp, startupco, bigtech')
    print(f'  - 4 applicants: alice, bob, charlie, diana')
    print(f'  - 5 jobs posted')
    print(f'  - 11 applications created')
