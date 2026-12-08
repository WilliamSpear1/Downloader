import json
import logging
import logging.config
import os
import sys

_configured = False


def configure_logging() -> None:
    """Configure process logging once using the environment-specific JSON file."""
    global _configured
    if _configured:
        return

    environment = os.environ.get("ENVIRONMENT") or "dev"
    path = f"/app/src/configuration/logging_config_{environment}.json"
    try:
        with open(path, encoding="utf-8") as config_file:
            logging.config.dictConfig(json.load(config_file))
    except (OSError, ValueError) as error:
        logging.basicConfig(
            level=logging.INFO,
            stream=sys.stdout,
            format="[%(asctime)s] [%(levelname)s] [PID:%(process)d] %(name)s: %(message)s",
        )
        logging.getLogger(__name__).warning("Using basic logging config: %s", error)
    else:
        logging.getLogger(__name__).info("Logging configured for %s.", environment)

    _configured = True
