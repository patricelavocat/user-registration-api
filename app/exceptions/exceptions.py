class ProcessingError(Exception):
    def __init__(self, msg: str) -> None:
        super().__init__("Processing error: %s" % msg)
