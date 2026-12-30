from collections import defaultdict


class RecordingStore:
    def __init__(self) -> None:
        self.calls: list[tuple[str, object]] = []
        self.data: dict = defaultdict(dict)

    def record(self, operation: str, value: object) -> object:
        self.calls.append((operation, value))
        return value

    async def health(self) -> bool:
        return True


class FakeQdrant(RecordingStore):
    pass


class FakeNeo4j(RecordingStore):
    pass


class FakeMinio(RecordingStore):
    pass


class FakeRedis(RecordingStore):
    pass
