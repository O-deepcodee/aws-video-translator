from flask import jsonify
from werkzeug.exceptions import HTTPException
from flask_jwt_extended import JWTManager

def register_error_handlers(app):
    @app.errorhandler(HTTPException)
    def handle_http_exception(e):
        response = e.get_response()
        response.data = jsonify({
            "error": e.name,
            "description": e.description
        }).data
        response.content_type = "application/json"
        return response, e.code

    @app.errorhandler(Exception)
    def handle_general_exception(e):
        app.logger.exception(e)
        return jsonify({"error": "InternalServerError", "description": "An unexpected error occurred."}), 500

    @app.after_request
    def wrap_response(response):
        response.headers["Content-Type"] = "application/json"
        return response
