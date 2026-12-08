from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.wait import WebDriverWait

from .directory_service import DirectoryService
from .downloader_service import DownloaderService
from ..model.chrome_driver import ChromeDriver
from ..task.download_task import download_task

from selenium.common import NoSuchElementException, TimeoutException
from selenium.webdriver.common.by import By
from .scraper_service import ScarperService
from ..configuration.logger_config import setup_logging

"""Celery task that orchestrates the full download pipeline: browser launch, scraping, and downloading.

Launches a headless Chrome browser, creates a download directory, then iterates
through each page to scrape video links and download them. Navigates to the next
page after each iteration until all pages are processed or no next page exists.

Args:
    url: The starting website URL to scrape for videos.
    number_of_pages: The number of pages to scrape sequentially.
    parent_directory: The top-level folder name for organizing downloads.
"""
logger = setup_logging(__name__)
class NavService:
    @staticmethod
    def run_browser(url: str, number_of_pages: int, parent_directory: str = "") -> None:
        chrome = ChromeDriver(url)
        try:
            driver = chrome.get_driver()
            directory_handler = DirectoryService()

            logger.info(f"Starting scrape -> {url}, Parent Dir: {parent_directory}")
            scarper = ScarperService(url, number_of_pages, parent_directory)
            path = directory_handler.create_directory(url, parent_directory)

            for page in range(1, number_of_pages + 1):
                logger.info(f"Processing page {page}/{number_of_pages}")

                videos = scarper.scrape_multiple_videos(driver, path)

                if videos:
                    for video in videos:
                        download_task.delay(video.to_dict())

                # find and click the next page if it exists
                try:
                    next_page_link = WebDriverWait(driver, 40).until(EC.element_to_be_clickable((By.CSS_SELECTOR, "li.next a")))
                    driver.execute_script("arguments[0].click()", next_page_link)
                except TimeoutException:
                    logger.warning("No next page link found on site.")
                    break
        finally:
            chrome.close_browser()
            logger.info("Scarping session finished for %s.", url)
