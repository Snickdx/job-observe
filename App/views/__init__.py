# blue prints are imported 
# explicitly instead of using *
from .user import user_views
from .index import index_views
from .auth import auth_views
from .admin import setup_admin
from .job import job_views
from .notification import notification_views
from .job_subscription import subscription_views


views = [user_views, index_views, auth_views, job_views, notification_views, subscription_views] 
# blueprints must be added to this list