import logging

from selenium.common import WebDriverException
from urllib3.exceptions import HTTPError as Urllib3HttpError
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium import webdriver
from selenium.webdriver.chrome.webdriver import WebDriver

from ..configuration.logger_config import setup_logging

logger = setup_logging(__name__)

"""
Manages a headless Chrome browser instance via Selenium for web scraping.
"""
class ChromeDriver:

    def __init__(self, url: str) -> None:
        self.url = url
        self.driver = self.browser()

    def get_driver(self) -> WebDriver:
        return self.driver

    def browser(self) -> WebDriver:
        options = Options()

        options.add_argument("--headless=new")  # modern headless mode
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")  # prevent /dev/shm size issues
        options.add_argument("--disable-gpu")
        options.add_argument("--disable-quic") # Disable QUIC(UDP) to force standard TCP which the proxy can handle
        options.add_argument("--proxy-bypass-list=<-loopback>")  # Bypass proxy for localhost
        options.add_argument('--disable-http2')  # Disable HTTP/2 to prevent issues with Selenium Wire's MITM proxy
        options.add_argument('--disable-software-rasterizer')  # Disable software rasterizer to prevent GPU-related issues in headless mode
        options.add_argument('--mute-audio')  # Mute audio to prevent potential issues with audio processing in headless mode

        service = Service(log_path="/app/logs/chromedriver.log", service_args=[])
        driver = webdriver.Chrome(service=service, options=options)

        try:
            driver.set_page_load_timeout(60)
            driver.get(self.url)
        except WebDriverException:
            driver.quit()
            raise

        return driver

    def close_browser(self) -> None:
        if not self.driver:
            logger.info("No browser instance to close.")
            return

        try:
            self.driver.quit()
        except (WebDriverException, Urllib3HttpError, OSError):
            logger.exception("driver.quit() failed for %s", self.url)
        else:
            logger.info("Browser closed successfully.")
