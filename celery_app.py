from celery import Celery
from datetime import timedelta
from config import Config
import os
import sys

# Ensure UTF-8 logging on Windows (optional)
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Create uploads directory if it doesn't exist
# It's good practice to ensure this exists before any tasks try to write to it.
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)

# Initialize Celery
celery_app = Celery(
    'instagram_automation',
    broker=Config.REDIS_URL,
    backend=Config.REDIS_URL,
    include=['tasks']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,

    beat_schedule={
        # Run monitor every 5 minutes to verify posts
        'monitor-instagram-post-status-every-5-minutes': {
            'task': 'tasks.monitor_instagram_post_status',
            'schedule': timedelta(minutes=5),
            'args': (),
        },
    },

    worker_send_task_events=True,
    task_track_started=True
)

# --- Runtime reliability config ---
celery_app.conf.broker_transport_options = {'visibility_timeout': 3600}
celery_app.conf.result_expires = 3600

"""
    # Define Celery Beat schedules
    beat_schedule={
        'check-scheduled-posts-every-minute': {
            'task': 'tasks.check_and_post_scheduled', # Assuming the task is in tasks.py
            'schedule': timedelta(minutes=1),         # Check every minute
            'args': (),                               # No arguments for this task
        },
        'monitor-instagram-post-status-every-5-minutes': {
            'task': 'tasks.monitor_instagram_post_status', # Assuming the task is in tasks.py
            'schedule': timedelta(minutes=5),               # Monitor status every 5 minutes
            'args': (),                                     # No arguments for this task
        },
    }
)
"""