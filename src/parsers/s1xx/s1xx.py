from pathlib import Path
from xml.etree import ElementTree as ET

from ..parser import Parser


class S1XXParser(Parser):


    def __init__(self, path: str | Path):

        super().__init__(path)

        self.catalog = self.path / "CATALOG.XML"

        if not self.catalog.is_file():
            raise FileNotFoundError(self.catalog)

        self.tree = ET.parse(self.catalog)
        self.root = self.tree.getroot()


    def parse(self):
        return { "catalog":  self.catalog,
                 "root":     self.root,
                 "datasets": self._get_datasets() }    


    def _get_datasets(self):
        return [path for path in self.path.rglob("DATASET_FILES/*") if path.is_file()]