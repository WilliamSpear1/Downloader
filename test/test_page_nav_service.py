import unittest
from unittest.mock import Mock, patch

from selenium.common import TimeoutException

from src.service.page_nav_service import NavService


class TestPageNavService(unittest.TestCase):
    @patch("src.service.page_nav_service.download_task")
    @patch("src.service.page_nav_service.WebDriverWait")
    @patch("src.service.page_nav_service.ScarperService")
    @patch("src.service.page_nav_service.DirectoryService")
    @patch("src.service.page_nav_service.ChromeDriver")
    def test_run_browser_single_page(
        self,
        mock_chrome_driver,
        mock_directory_service,
        mock_scraper_service,
        mock_wait,
        mock_download_task,
    ):
        driver = Mock()
        chrome = Mock()
        chrome.get_driver.return_value = driver
        mock_chrome_driver.return_value = chrome

        directory = Mock()
        directory.create_directory.return_value = "/videos/TEST"
        mock_directory_service.return_value = directory

        video1 = Mock()
        video1.to_dict.return_value = {"title": "One", "link": "https://one", "path": "/videos"}
        video2 = Mock()
        video2.to_dict.return_value = {"title": "Two", "link": "https://two", "path": "/videos"}
        scraper = Mock()
        scraper.scrape_multiple_videos.return_value = [video1, video2]
        mock_scraper_service.return_value = scraper

        wait = Mock()
        wait.until.side_effect = TimeoutException()
        mock_wait.return_value = wait

        NavService.run_browser("https://example.com/videos", 1, "TestParent")

        mock_chrome_driver.assert_called_once_with("https://example.com/videos")
        directory.create_directory.assert_called_once_with("https://example.com/videos", "TestParent")
        mock_scraper_service.assert_called_once_with("https://example.com/videos", 1, "TestParent")
        scraper.scrape_multiple_videos.assert_called_once_with(driver, "/videos/TEST")
        mock_download_task.delay.assert_any_call(video1.to_dict.return_value)
        mock_download_task.delay.assert_any_call(video2.to_dict.return_value)
        chrome.close_browser.assert_called_once()

    @patch("src.service.page_nav_service.download_task")
    @patch("src.service.page_nav_service.WebDriverWait")
    @patch("src.service.page_nav_service.ScarperService")
    @patch("src.service.page_nav_service.DirectoryService")
    @patch("src.service.page_nav_service.ChromeDriver")
    def test_run_browser_multiple_pages(
        self,
        mock_chrome_driver,
        mock_directory_service,
        mock_scraper_service,
        mock_wait,
        mock_download_task,
    ):
        driver = Mock()
        chrome = Mock()
        chrome.get_driver.return_value = driver
        mock_chrome_driver.return_value = chrome

        directory = Mock()
        directory.create_directory.return_value = "/videos/TEST"
        mock_directory_service.return_value = directory

        scraper = Mock()
        scraper.scrape_multiple_videos.side_effect = [[Mock()], [Mock()]]
        mock_scraper_service.return_value = scraper

        mock_wait.return_value.until.return_value = Mock()

        NavService.run_browser("https://example.com/videos", 2)

        self.assertEqual(scraper.scrape_multiple_videos.call_count, 2)
        self.assertEqual(mock_download_task.delay.call_count, 2)
        self.assertEqual(driver.execute_script.call_count, 2)
        chrome.close_browser.assert_called_once()

    @patch("src.service.page_nav_service.download_task")
    @patch("src.service.page_nav_service.WebDriverWait")
    @patch("src.service.page_nav_service.ScarperService")
    @patch("src.service.page_nav_service.DirectoryService")
    @patch("src.service.page_nav_service.ChromeDriver")
    def test_run_browser_no_videos(
        self,
        mock_chrome_driver,
        mock_directory_service,
        mock_scraper_service,
        mock_wait,
        mock_download_task,
    ):
        driver = Mock()
        chrome = Mock()
        chrome.get_driver.return_value = driver
        mock_chrome_driver.return_value = chrome

        directory = Mock()
        directory.create_directory.return_value = "/videos/TEST"
        mock_directory_service.return_value = directory

        scraper = Mock()
        scraper.scrape_multiple_videos.return_value = []
        mock_scraper_service.return_value = scraper
        mock_wait.return_value.until.side_effect = TimeoutException()

        NavService.run_browser("https://example.com/videos", 1)

        mock_download_task.delay.assert_not_called()
        chrome.close_browser.assert_called_once()

    @patch("src.service.page_nav_service.ScarperService")
    @patch("src.service.page_nav_service.DirectoryService")
    @patch("src.service.page_nav_service.ChromeDriver")
    def test_run_browser_exception_always_closes(
        self,
        mock_chrome_driver,
        mock_directory_service,
        mock_scraper_service,
    ):
        driver = Mock()
        chrome = Mock()
        chrome.get_driver.return_value = driver
        mock_chrome_driver.return_value = chrome

        directory = Mock()
        directory.create_directory.return_value = "/videos/TEST"
        mock_directory_service.return_value = directory

        scraper = Mock()
        scraper.scrape_multiple_videos.side_effect = RuntimeError("Scraping failed")
        mock_scraper_service.return_value = scraper

        with self.assertRaisesRegex(RuntimeError, "Scraping failed"):
            NavService.run_browser("https://example.com/videos", 1)

        chrome.close_browser.assert_called_once()

    @patch("src.service.page_nav_service.WebDriverWait")
    @patch("src.service.page_nav_service.ScarperService")
    @patch("src.service.page_nav_service.DirectoryService")
    @patch("src.service.page_nav_service.ChromeDriver")
    def test_run_browser_waits_for_next_page(
        self,
        mock_chrome_driver,
        mock_directory_service,
        mock_scraper_service,
        mock_wait,
    ):
        driver = Mock()
        chrome = Mock()
        chrome.get_driver.return_value = driver
        mock_chrome_driver.return_value = chrome

        directory = Mock()
        directory.create_directory.return_value = "/videos/TEST"
        mock_directory_service.return_value = directory

        scraper = Mock()
        scraper.scrape_multiple_videos.return_value = []
        mock_scraper_service.return_value = scraper
        mock_wait.return_value.until.side_effect = TimeoutException()

        NavService.run_browser("https://example.com/videos", 2)

        mock_wait.assert_called_once_with(driver, 40)
        mock_wait.return_value.until.assert_called_once()
        chrome.close_browser.assert_called_once()

    @patch("src.service.page_nav_service.WebDriverWait")
    @patch("src.service.page_nav_service.ScarperService")
    @patch("src.service.page_nav_service.DirectoryService")
    @patch("src.service.page_nav_service.ChromeDriver")
    def test_run_browser_default_parent_directory(
        self,
        mock_chrome_driver,
        mock_directory_service,
        mock_scraper_service,
        mock_wait,
    ):
        driver = Mock()
        chrome = Mock()
        chrome.get_driver.return_value = driver
        mock_chrome_driver.return_value = chrome

        directory = Mock()
        directory.create_directory.return_value = "/videos/TEST"
        mock_directory_service.return_value = directory

        scraper = Mock()
        scraper.scrape_multiple_videos.return_value = []
        mock_scraper_service.return_value = scraper
        mock_wait.return_value.until.side_effect = TimeoutException()

        NavService.run_browser("https://example.com/videos", 1)

        directory.create_directory.assert_called_once_with("https://example.com/videos", "")
        mock_scraper_service.assert_called_once_with("https://example.com/videos", 1, "")

if __name__ == '__main__':
    unittest.main()