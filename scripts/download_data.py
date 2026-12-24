import json
import shutil
import urllib.request
import zipfile
from pathlib import Path

URL_TIMEOUT  = 60 # s
ROOT         = Path(__file__).resolve().parent.parent
CONFIG       = ROOT / "data" / "dependencies.json"
DOWNLOAD_DIR = ROOT / "data"


def download_dataset(dataset):

    name        = dataset["name"]
    url         = dataset["url"]
    destination = DOWNLOAD_DIR / dataset["destination"]
    extract     = dataset.get("extract", False)

    archive = DOWNLOAD_DIR / f"{dataset['destination']}.zip"

    if destination.exists():
        print(f"Skipping {name} (already exists)")
        return

    print(f"Downloading {name}...")

    try:
        with urllib.request.urlopen(url, 
                                    timeout = URL_TIMEOUT) as response, open(archive, "wb") as file:
            shutil.copyfileobj(response, file)

        if extract:
            print(f"Extracting {name}...")

            destination.mkdir(parents  = True, 
                              exist_ok = True)

            with zipfile.ZipFile(archive) as zip_file:
                zip_file.extractall(destination)

            archive.unlink()

        else:
            print(f"Download complete: {archive}")

        print(f"Completed: {name}")

    except Exception:
        if archive.exists():
            archive.unlink()

        raise


def main():

    if not CONFIG.exists():
        raise FileNotFoundError(f"Dependencies file not found: {CONFIG}")

    DOWNLOAD_DIR.mkdir(parents  = True, 
                       exist_ok = True)

    with open(CONFIG, "r", encoding = "utf-8") as file:
        dependencies = json.load(file)

    for dataset in dependencies["datasets"]:
        download_dataset(dataset)


if __name__ == "__main__":
    main()