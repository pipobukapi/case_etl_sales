from pathlib import Path

from .sale import Sale

class Extraction:
    @staticmethod
    def from_csv(file_path: str | Path) -> list[Sale]:
        raise NotImplementedError
