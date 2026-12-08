import logging

from ..configuration.celery_app import celery_app
from ..service.page_nav_service import NavService

logger = logging.getLogger(__name__)
SCRAPING_LIMIT=30*60

@celery_app.task(
    name="nav_task",
    queue="nav_queue",
    soft_time_limit=SCRAPING_LIMIT, # scraping only, no downloads.
    time_limit=SCRAPING_LIMIT + 120  # per video, set to your longest video's realistic time
)
def nav_task(url: str, number_of_pages: int, parent_directory: str = "") -> None:
    NavService.run_browser(url, number_of_pages, parent_directory)