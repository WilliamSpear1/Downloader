import os

from kombu import Queue

class Config:
    broker_url = os.environ.get('CELERY_BROKER_URL')
    result_backend = os.environ.get('CELERY_RESULT_BACKEND')
    task_default_queue = 'downloader_queue'
    task_queues = (
        Queue("downloader_queue"),
        Queue("nav_queue"),
        Queue("download_queue"),
    )
    task_serializer = 'json'
    result_serializer = 'json'
    accept_content = ['json']
    timezone = 'UTC'
    enable_utc = True
    include = [
        'src.task.nav_task',
        'src.task.download_task',
    ]

    worker_prefetch_multiplier = 1
    task_acks_late = True  # keep only if consumer_timeout is raised (below)
    task_reject_on_worker_lost = False  # don't re-run a download after a worker crash
    task_track_started = True

    worker_concurrency = 2
    worker_max_tasks_per_child = 1  # fresh process per task, frees leaked memory
    worker_max_memory_per_child = 1_500_000  # KiB, recycle if a process bloats
    worker_cancel_long_running_tasks_on_connection_loss = True
    worker_hijack_root_logger = False
    worker_redirect_stdouts = False