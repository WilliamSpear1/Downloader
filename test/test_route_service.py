import unittest
from unittest.mock import Mock, patch

from src.service.route_service import RouteService


class TestRouteService(unittest.TestCase):
    """Tests for RouteService URL routing and local task dispatch."""

    def setUp(self) -> None:
        self.service = RouteService()

    def test_init(self):
        self.assertIsNone(self.service.task_id)

    def test_task_id_getter_and_setter(self):
        self.service.task_id = "task-123"
        self.assertEqual(self.service.task_id, "task-123")

    @patch.object(RouteService, "handle_free")
    def test_route_url_uses_single_local_workflow(self, mock_handle_free):
        mock_handle_free.return_value = "task-free-456"

        result = self.service.route_url(
            "https://videos.com/video/456",
            "MyVideos",
            3,
        )

        self.assertEqual(result, "task-free-456")
        self.assertEqual(self.service.task_id, "task-free-456")
        mock_handle_free.assert_called_once_with(
            "https://videos.com/video/456",
            "MyVideos",
            3,
        )

    @patch.object(RouteService, "handle_free")
    def test_route_url_defaults_number_of_pages(self, mock_handle_free):
        mock_handle_free.return_value = "task-123"

        result = self.service.route_url("https://videos.com/video", "Parent")

        self.assertEqual(result, "task-123")
        mock_handle_free.assert_called_once_with(
            "https://videos.com/video",
            "Parent",
            0,
        )

    @patch.object(RouteService, "handle_free", return_value=None)
    def test_route_url_rejects_missing_task_id(self, mock_handle_free):
        with self.assertRaises(TypeError):
            self.service.route_url("https://videos.com/video", "Parent", 1)

        mock_handle_free.assert_called_once_with(
            "https://videos.com/video",
            "Parent",
            1,
        )

    @patch("src.service.route_service.run_browser")
    def test_handle_free_queues_celery_task(self, mock_run_browser):
        mock_task = Mock()
        mock_task.id = 12345
        mock_run_browser.delay.return_value = mock_task

        result = self.service.handle_free(
            "https://videos.com/video",
            "Parent",
            2,
        )

        self.assertEqual(result, "12345")
        mock_run_browser.delay.assert_called_once_with(
            "https://videos.com/video",
            2,
            "Parent",
        )


if __name__ == "__main__":
    unittest.main()
