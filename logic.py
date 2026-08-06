"""Application logic — no NiceGUI imports here."""


class Stopwatch:
    def __init__(self) -> None:
        self.seconds = 0

    def tick(self) -> None:
        self.seconds += 1


def do_something() -> None:
    """Placeholder — replace with real functionality."""
