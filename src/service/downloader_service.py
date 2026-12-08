import json
from typing import Any

from yt_dlp.utils import DownloadError
from yt_dlp import YoutubeDL

from ..configuration.logger_config import setup_logging
from ..model.video import Video

logger = setup_logging(__name__)

"""
Downloads videos using yt-dlp, with support for duration filtering and configurable options.
"""
class DownloaderService:
    """
    Download a single video using yt-dlp with the given options.

    Sets the output template path and attempts to download the video,
    logging any errors or failures.

    Args:
        video: The Video object containing the title, link, and path.
    """
    def download_video(self, video: Video) -> None:
        opts = self.safe_load_opts()
        opts['match_filter'] = self.skip_short_videos #Filter out videos shorter than 20 minutes
        video_path = f"{video.path}/{video.title}"

        opts['outtmpl'] = video_path + ".%(ext)s"

        with YoutubeDL(opts) as ydl:
            ydl.download([video.link])

    """
    yt-dlp match_filter callback to skip videos shorter than 20 minutes.

    Args:
        info_dict: Dictionary containing video metadata from yt-dlp.
        incomplete: Whether the video info is incomplete (duration unknown).

    Returns:
        A rejection reason string if the video should be skipped, or None to accept it.
    """
    @staticmethod
    def skip_short_videos(info_dict: dict, *, incomplete: bool) -> str | None:
        duration = info_dict.get("duration")

        if incomplete and duration is None:
            logger.warning("Video is incomplete and duration is unknown. Skipping.")
            return None

        if duration is not None and duration < 20 * 60:  # 20 mins in seconds
            logger.info(f"Video too short: {duration / 60:.1f} minutes")
            return f"Video too short: {duration / 60:.1f} minutes"
        return None  # Accept the video

    """
    Load yt-dlp configuration options from a JSON file.

    Reads the options from /app/src/configuration/yt_dlp.json. Falls back
    to an empty dict if the file is missing or contains invalid JSON.

    Returns:
        A dictionary of yt-dlp options, or an empty dict on failure.
    """
    @staticmethod
    def safe_load_opts() -> Any:
        try:
            with open("/app/src/configuration/yt_dlp.json", "r") as file:
                opts = json.load(file)
                logger.info("Loaded yt_dlp options from yt_dlp_opts.json")
                return opts
        except (FileNotFoundError, json.JSONDecodeError) as e:
            logger.warning(f"Could not load yt_dlp options: {e}. Using default options.")
            return {}