def doc_error_400(description: str, example: str) -> dict:
    return {
        400: {
            "description": f"Bad Request - {description}",
            "content": {"application/json": {"example": {"error": example}}},
        }
    }


def doc_error_401() -> dict:
    return {
        401: {
            "description": "Unauthorized - Invalid credentials",
            "content": {"application/json": {"example": {"detail": "Invalid credentials"}}},
        }
    }


def doc_error_404(description: str, example: str) -> dict:
    return {
        404: {
            "description": f"Not Found - {description}",
            "content": {"application/json": {"example": {"error": example}}},
        }
    }


def doc_error_422(field: str, msg: str) -> dict:
    return {
        422: {
            "description": "Validation Error - Invalid request data",
            "content": {
                "application/json": {
                    "example": {
                        "detail": [
                            {
                                "loc": ["body", field],
                                "msg": msg,
                                "type": f"value_error.{field}",
                            }
                        ]
                    }
                }
            },
        }
    }


def doc_error_429() -> dict:
    return {
        429: {
            "description": "Too Many Requests - Rate limit exceeded",
            "content": {"application/json": {"example": {"error": "Rate limit exceeded"}}},
        }
    }


def doc_error_500() -> dict:
    return {
        500: {
            "description": "Internal Server Error - Unexpected error",
            "content": {"application/json": {"example": {"error": "Internal error"}}},
        }
    }
