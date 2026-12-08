from celery import Celery
from celery.signals import setup_logging

from .celery_conf import Config
from .logger_config import configure_logging


@setup_logging.connect
def _configure_celery_logging(**kwargs) -> None:
    configure_logging()

"""
Create and configure the Celery application instance for async task processing.

Returns:
    A configured Celery app connected to the Redis broker.
"""
def make_celery_app() -> Celery:
    app = Celery("downloader")
    app.config_from_object(Config)

    return app

# Create a single shared app instance
celery_app = make_celery_app()