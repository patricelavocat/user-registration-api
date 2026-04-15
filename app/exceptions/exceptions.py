class UserAlreadyExists(Exception):
    def __init__(self, email: str) -> None:
        super().__init__()
        self.email = email


class ObjNotFound(Exception):
    def __init__(self, object_name: str) -> None:
        super().__init__()
        self.object_name = object_name


class ProcessingError(Exception):
    def __init__(self, msg: str) -> None:
        super().__init__("Processing error: %s" % msg)
