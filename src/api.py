import logging

from flask import Flask, Response, request, jsonify
from flask_cors import CORS

from .configuration.logger_config import configure_logging
from .service.route_service import RouteService

configure_logging()

logger = logging.getLogger(__name__)
api = Flask( __name__)
CORS(api)

"""
Handle incoming download requests by validating the URL and routing it to the appropriate service.

Expects a JSON body with 'url' (required), 'parent_directory' (optional),
and 'number_of_pages' (optional, defaults to 1).

Returns:
    A JSON response with either a success status (202) or an error message (400/500).
"""
@api.route("/download", methods=['POST'])
def download() -> tuple[Response, int]:
    route_service = RouteService()

    # Form Data
    url = request.json.get("url")
    parent_directory = request.json.get("parent_directory")
    number_of_pages = int(request.json.get("number_of_pages") or 1)

    if url is None:
        return jsonify({"error": "url required"}), 400

    task_id = route_service.route_url(url, parent_directory, number_of_pages)
    logger.info(f"Task Id In Flask Route: {task_id}")

    if task_id is None:
        return jsonify({"error": "Could not process url request"}), 500
    else:
        return jsonify({"status": "success"}), 202
