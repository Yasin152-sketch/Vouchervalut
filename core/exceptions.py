# import math
# from rest_framework.views import exception_handler
# from rest_framework.exceptions import Throttled
# from rest_framework.response import Response
# from rest_framework import status


# def custom_exception_handler(exc, context):
#     response = exception_handler(exc, context)


#     if isinstance(exc, Throttled):
#         wait_time = math.ceil(exc.wait) if exc.wait else 60
#         custom_data = {
#             "status": "error",
#             "error_code": "RATE_LIMIT_EXCEEDED",
#             "message": f"Too many requests! send to server {wait_time} please wait and then try again sometimes later!.",
#             "wait_seconds": wait_time,
#         }
#         return Response(custom_data, status=status.HTTP_429_TOO_MANY_REQUESTS)

#     return response


# import math
# from rest_framework import status
# from rest_framework.exceptions import Throttled
# from rest_framework.response import Response
# from rest_framework.views import exception_handler


# def custom_exception_handler(exc, context):
#     response = exception_handler(exc, context)

#     if isinstance(exc, Throttled):
#         wait_time = math.ceil(exc.wait) if exc.wait else 60
#         msg = f"Too many requests! Please wait {wait_time} seconds and try again."
#         custom_data = {
#             "status": "error",
#             "error_code": "RATE_LIMIT_EXCEEDED",
#             "error": msg,
#             "message": msg,
#             "wait_seconds": wait_time,
#         }
#         return Response(
#             custom_data,
#             status=status.HTTP_429_TOO_MANY_REQUESTS,
#             headers={"Retry-After": str(wait_time)},
#         )

#     return response


import math
from rest_framework import status
from rest_framework.exceptions import Throttled
from rest_framework.response import Response
from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if isinstance(exc, Throttled):
        wait_time = math.ceil(exc.wait) if exc.wait else 60
        msg = (
            f"Your rate limiting is ON! Too many requests detected. "
            f"Please wait {wait_time} seconds and try again."
        )
        custom_data = {
            "status": "error",
            "error_code": "RATE_LIMIT_EXCEEDED",
            "error": msg,
            "message": msg,
            "wait_seconds": wait_time,
        }
        return Response(
            custom_data,
            status=status.HTTP_429_TOO_MANY_REQUESTS,
            headers={"Retry-After": str(wait_time)},
        )

    return response
