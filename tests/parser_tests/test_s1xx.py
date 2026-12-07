from pathlib               import Path
from src.parsers.s1xx.s1xx import S1XXParser


ROOT     = next(p for p in Path(__file__).resolve().parents if (p / "pixi.toml").exists())
DATA_DIR = ROOT / "data"


def test_s1xx():

    catalogs = list(DATA_DIR.rglob("CATALOG.XML"))

    assert catalogs, "No S-100 catalogues found."

    for catalog in catalogs:

        print(f"\nTesting: {catalog.parent}")

        parser = S1XXParser(catalog.parent)
        data   = parser.parse()

        assert data["catalog"].exists(), "S-100 catalogue file does not exist."
        assert data["root"] is not None, "Failed to parse S-100 catalogue XML."
        assert data["datasets"], "No S-100 dataset files found."
        assert "support_files" in data, "Support files missing from parser output."

        print(f"Catalog: {data['catalog'].name}")
        print(f"Root tag: {data['root'].tag}")
        print(f"{len(data['datasets'])} dataset files found.")
        print(f"{len(data['support_files'])} support files found.")