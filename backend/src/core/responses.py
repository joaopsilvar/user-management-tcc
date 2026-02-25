import json

from aws_lambda_powertools.event_handler import Response


class BaseResponse(Response):
    def __init__(self, status_code: int, message: str):
        payload = {"message": message, "status_code": status_code}
        super().__init__(
            status_code=status_code,
            content_type="application/json",
            body=json.dumps(payload),
        )

class NoContentResponse(BaseResponse):
    def __init__(self):
        super().__init__(status_code=204, message="No content")

class NotFoundResponse(BaseResponse):
    def __init__(self, message: str = "Resource not found"):
        super().__init__(status_code=404, message=message)

class ConflictResponse(BaseResponse):
    def __init__(self, message: str = "Conflict"):
        super().__init__(status_code=409, message=message)

class UnprocessableEntityResponse(BaseResponse):
    def __init__(self, message: str = "Unprocessable entity"):
        super().__init__(status_code=422, message=message)

class InternalServerErrorResponse(BaseResponse):
    def __init__(self, message: str = "Internal server error"):
        super().__init__(status_code=500, message=message)