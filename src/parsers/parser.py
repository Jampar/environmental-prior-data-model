from abc import ABC, abstractmethod
from pathlib import Path


class Parser(ABC):

    product_type: str | None = None
    path:         Path


    def __init__(self, path: str | Path):

        self.path = Path(path)

        if not self.path.exists():
            raise FileNotFoundError(self.path)


    @abstractmethod
    def parse(self):
        """Parse the dataset into the common environmental data model."""
        pass