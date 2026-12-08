import logging

from .logger_config import setup_logging

logger = setup_logging(__name__)

"""
Holds runtime configuration loaded from environment variables, including website names and service URLs.
"""
class Properties:

    def __init__(self) -> None:
        self._website_names = {}
        self._url = ""

    @property
    def url(self) -> str:
        return self._url

    @url.setter
    def url(self, value: str) -> None:
       self._url  = value

    @property
    def website_names(self) -> dict:
        return self._website_names

    @website_names.setter
    def website_names(self, value: dict) -> None:
        self._website_names = value