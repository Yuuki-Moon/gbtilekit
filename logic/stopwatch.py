"""Stopwatch state and behavior."""


class Stopwatch:
    def __init__(self) -> None:
        self.seconds = 0

    def tick(self) -> None:
        self.seconds += 1
