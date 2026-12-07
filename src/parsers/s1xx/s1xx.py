from pathlib import Path
from xml.etree import ElementTree as ET

from ..parser import Parser


class S1XXParser(Parser):


    fname_dataset = "DATASET_FILES"
    fname_support = "SUPPORT_FILES"

    catalog:    Path
    tree:       ET.ElementTree
    root:       ET.Element


    def __init__(self, path: str | Path):

        super().__init__(path)

        self.catalog = self.path / "CATALOG.XML"

        if not self.catalog.is_file():
            raise FileNotFoundError(self.catalog)

        self.tree = ET.parse(self.catalog)
        self.root = self.tree.getroot()


    def parse(self):

        return { "catalog":       self.catalog,
                 "root":          self.root,
                 "datasets":      self._get_datasets(),
                 "support_files": self._get_support_files() }
    

    def _get_datasets(self):

        return [path for path in self.path.rglob(f"{self.fname_dataset}/*") if path.is_file()]


    def _get_support_files(self):

        return [path for path in self.path.rglob(f"{self.fname_support}/*") if path.is_file()]