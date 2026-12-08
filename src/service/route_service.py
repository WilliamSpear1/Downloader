import logging

from ..configuration.logger_config import setup_logging
from .page_nav_service import run_browser

logger = setup_logging(__name__)

"""
Routes incoming download requests to the local Celery download worker.
"""
class RouteService:
    def __init__(self) -> None:
        self._task_id = None

    @property
    def task_id(self) -> str | None:
        return self._task_id

    @task_id.setter
    def task_id(self, value: str) -> None:
        self._task_id = value

    """
    Route a download request to the appropriate handler and return the task ID.

    Args:
        url: The website URL to scrape for videos.
        parent_directory: The top-level folder name for organizing downloads.
        number_of_pages: The number of pages to scrape (defaults to 0).

    Returns:
        The Celery task ID string.

    Raises:
        TypeError: If the task ID is None after routing.
    """
    def route_url(
            self,
            url: str,
            parent_directory: str,
            number_of_pages: int = 0
    ) -> str:
        self._task_id = self.handle_free(url, parent_directory, number_of_pages)

        if self._task_id is None:
            raise TypeError("Expected Task Id to be provided a value.")

        return self._task_id

    """
    Queue a local Celery task to scrape and download videos from the given URL.

    Args:
        url: The website URL to scrape for videos.
        parent_directory: The top-level folder name for organizing downloads.
        number_of_pages: The number of pages to scrape (defaults to 0).

    Returns:
        The local Celery task ID string.
    """
    @staticmethod
    def handle_free(url: str, parent_directory: str, number_of_pages: int = 0) -> str:
        task = run_browser.delay(url, number_of_pages, parent_directory)
        return str(task.id)
