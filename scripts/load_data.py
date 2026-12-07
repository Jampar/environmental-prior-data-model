from pathlib import Path
from urllib.request import urlretrieve
from zipfile import ZipFile
from tqdm import tqdm

import json


ROOT         = Path(__file__).resolve().parents[1]
DATA_DIR     = ROOT / "data"
DEPENDENCIES = ROOT / "data-dependencies.json"


def download(url, archive):

    with tqdm(unit="B", unit_scale=True, unit_divisor=1024, desc="Downloading") as progress:

        def update(blocks, block_size, total_size):
            if total_size > 0:
                progress.total = total_size
            progress.update(max(0, blocks * block_size - progress.n))

        urlretrieve(url, archive, reporthook = update)


def extract(archive, destination):

    with ZipFile(archive, "r") as zip_file:

        members = zip_file.infolist()
        for member in members:

            target = (destination / member.filename).resolve()

            if not target.is_relative_to(destination.resolve()):
                raise ValueError(f"Unsafe archive path: {member.filename}")

        with tqdm(members, desc="Extracting", unit="file") as progress:
            for member in progress:
                zip_file.extract(member, destination)


def download_data():

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    with open(DEPENDENCIES, "r", encoding="utf-8") as file:
        datasets = json.load(file)["datasets"]

    for dataset in datasets:

        name        = dataset["name"]
        url         = dataset["url"]
        destination = DATA_DIR / dataset["destination"]
        extract_zip = dataset.get("extract", False)

        destination.mkdir(parents=True, exist_ok=True)

        archive = destination / Path(url.split("?")[0]).name
        marker  = destination / ".complete"

        if marker.exists():
            print(f"Skipping {name}: already downloaded.")
            continue

        print(f"\nProcessing {name}")

        download(url, archive)

        if extract_zip:
            extract(archive, destination)
            archive.unlink()

        marker.touch()

        print(f"Completed: {name}")


if __name__ == "__main__":
    download_data()