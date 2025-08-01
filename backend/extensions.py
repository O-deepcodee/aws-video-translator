from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_cors import CORS

# Initialize Flask extensions

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
# Use JWT identity for rate-limiting key, fallback to remote address
limiter = Limiter(key_func=lambda: get_remote_address(), headers_enabled=True)
cors = CORS()
