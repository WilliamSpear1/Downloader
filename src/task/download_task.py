import logging

from yt_dlp.utils import DownloadError

from ..service.downloader_service import DownloaderService
from ..model.video import Video
from ..configuration.celery_app import celery_app

logger = logging.getLogger(__name__)
DOWNLOAD_LIMIT=2*3600

@celery_app.task(
    name="download_task",
    queue="download_queue",
    soft_time_limit=DOWNLOAD_LIMIT,
    time_limit=DOWNLOAD_LIMIT + 120,
    autoretry_for=(DownloadError,),
    retry_backoff=True,
    retry_backoff_max=900,
    retry_jitter=True,
    max_retries=3
)
def download_task(item: dict) -> None:
      DownloaderService().download_video(Video.from_dict(item))