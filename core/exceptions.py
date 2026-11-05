import math
from rest_framework.views import exception_handler
from rest_framework.exceptions import Throttled
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    # Agar request Rate Limit (Throttled) ki wajah se ruki hai
    if isinstance(exc, Throttled):
        wait_time = math.ceil(exc.wait) if exc.wait else 60
        custom_data = {
            "status": "error",
            "error_code": "RATE_LIMIT_EXCEEDED",
            "message": f"Too many requests! Kripya {wait_time} seconds baad dobara koshish karein.",
            "wait_seconds": wait_time,
        }
        return Response(custom_data, status=status.HTTP_429_TOO_MANY_REQUESTS)

    return response
