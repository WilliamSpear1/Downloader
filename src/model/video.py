import logging
import re
from typing import Any

from ..configuration.logger_config import setup_logging

logger = setup_logging(__name__)

"""
Represents a video with a title, link, and download path. 
Handles title reformatting for hyphen-separated names.
"""
class Video:
    def __init__(
            self,
            title: str = "",
            link: str = "",
            path: str = "",
            *,
            normalize: bool = True
    ) -> None:
        if normalize:
            position = -1 if "hit" in link else 1
            self._title = self.get_videos_title(video_title=title, title_position=position)
        else:
            self._title = title
        self._link = link
        self._path = path

    @property
    def title(self) -> str:
        return self._title

    @title.setter
    def title(self, title: str) -> None:
        self._title = title

    @property
    def link(self) -> str:
        return self._link

    @link.setter
    def link(self, link: str) -> None:
        self._link = link

    @property
    def path(self) -> str:
        return self._path

    @path.setter
    def path(self, path: str) -> None:
        self._path = path

    def get_videos_title(
        self,
        video_title:str,
        title_position:int,
    ) -> str:
        if title_position == -1 and "[" in video_title:
            logger.info("Video Title are ready formatted.")
            return video_title

        no_space_string = re.sub(r"\s", "", self._clean_title(video_title)) # Remove white space from string
        parts = no_space_string.split('-')

        if 1 >= len(parts) >= title_position: # if there is only one element in title then just return it with no spaces.
            return no_space_string

        title = parts[title_position].strip()

        if title_position != -1:
            names = parts[title_position +1:]
        else:
            names = parts[:title_position]

        names_str = ", ".join(n.strip() for n in names if n.strip())

        if names_str:
            return f"[{names_str}]{title}"

        return title

    def _clean_title(self, url: str) -> str:
        return re.sub(r"[.,+,]", "", url).strip("_")

    def to_dict(self) -> dict[str, str]:
        return {"title": self._title, "link": self._link, "path": self._path}

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Video":
        return cls(
            title=data["title"],
            link=data["link"],
            path=data["path"],
            normalize=False
        )