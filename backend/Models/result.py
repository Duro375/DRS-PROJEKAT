import enum

class ResultType(str, enum.Enum):
    success = "success"
    failed = "failed"

class Result[T]:
    def __init__(self, rt: ResultType, message: str, data: T) -> None:
        self.rt = rt
        self.message = message
        self.data = data