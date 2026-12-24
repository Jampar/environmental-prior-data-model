#!/usr/bin/env bash

set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

CONFIG="$ROOT/data/dependencies.json"
DOWNLOAD_DIR="$ROOT/data/download"

# Check dependencies
for cmd in curl jq unzip; do
    command -v "$cmd" >/dev/null 2>&1 || {
        echo "Error: $cmd is required."
        exit 1
    }
done

# Check configuration
if [[ ! -f "$CONFIG" ]]; then
    echo "Error: Dependencies file not found: $CONFIG"
    exit 1
fi

mkdir -p "$DOWNLOAD_DIR"

# Process datasets
while IFS= read -r dataset; do

    NAME="$(jq -r '.name' <<< "$dataset")"
    URL="$(jq -r '.url' <<< "$dataset")"
    DEST="$(jq -r '.destination' <<< "$dataset")"
    EXTRACT="$(jq -r '.extract // false' <<< "$dataset")"

    DESTINATION="$DOWNLOAD_DIR/$DEST"
    ARCHIVE="$DOWNLOAD_DIR/$DEST.zip"

    if [[ -e "$DESTINATION" ]]; then
        echo "Skipping $NAME (already exists)"
        continue
    fi

    echo "Downloading $NAME..."

    curl -fL --retry 3 --progress-bar \
        -o "$ARCHIVE" \
        "$URL"

    if [[ "$EXTRACT" == "true" ]]; then

        echo "Extracting $NAME..."

        mkdir -p "$DESTINATION"
        unzip -q "$ARCHIVE" -d "$DESTINATION"

        rm -f "$ARCHIVE"

    else

        echo "Download complete: $ARCHIVE"

    fi

    echo "Completed: $NAME"

done < <(jq -c '.datasets[]' "$CONFIG")