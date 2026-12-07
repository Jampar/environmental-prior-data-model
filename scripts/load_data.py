from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
import json


ROOT         = Path(__file__).resolve().parent.parent
DATA_DIR     = ROOT / "data"
DEPENDENCIES = ROOT / "data-dependencies.json"


def download_data():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(DEPENDENCIES, "r", encoding="utf-8") as file:
        datasets = json.load(file)["datasets"]

    for dataset in datasets:

        name        = dataset["name"]
        url         = dataset["url"]
        destination = DATA_DIR / dataset["destination"]
        extract     = dataset.get("extract", False)

        destination.mkdir(parents=True, exist_ok=True)

        archive = destination / Path(url.split("?")[0]).name
        marker  = destination / ".complete"

        if marker.exists():
            print(f"Skipping {name}: already downloaded.")
            continue

        print(f"Downloading {name}...")

        urlretrieve(url, archive)

        if extract:

            print(f"Extracting {name}...")

            with ZipFile(archive, "r") as zip_file:
                for member in zip_file.infolist():

                    target = (destination / member.filename).resolve()

                    if not target.is_relative_to(destination.resolve()):
                        raise ValueError(f"Unsafe archive path: {member.filename}")

                zip_file.extractall(destination)

            archive.unlink()

        marker.touch()

        print(f"Completed: {name}")


if __name__ == "__main__":
    download_data()