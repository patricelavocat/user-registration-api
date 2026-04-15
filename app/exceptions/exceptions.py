class UserAlreadyExists(Exception):
    def __init__(self, email: str) -> None:
        super().__init__()
        self.email = email


class ProcessingError(Exception):
    def __init__(self, msg: str) -> None:
        super().__init__("Processing error: %s" % msg)
