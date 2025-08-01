import logging
import traceback
from aws_xray_sdk.core import patch_all, xray_recorder

# Patch all supported libraries for X-Ray
patch_all()

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def handle_errors(func):
    """
    Decorator to catch exceptions, log them, and capture in X-Ray before rethrowing.
    """
    def wrapper(event, context):
        try:
            return func(event, context)
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {traceback.format_exc()}")
            xray_recorder.capture_exception(e)
            raise
    return wrapper
