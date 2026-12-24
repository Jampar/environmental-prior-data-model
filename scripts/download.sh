#!/usr/bin/env bash

set -euo pipefail

URL="https://assets.admiralty.co.uk/public/documents/2026-03/All%20S-100%20trial%20data%20sets.zip?VersionId=Vy8qRa7Bvb0RFsebTwsPbV7_cRWKHWnr"

DEST="ukho-s100-trial-data"
ZIP="${DEST}.zip"

# Check dependencies
for cmd in curl unzip; do
    command -v "$cmd" >/dev/null 2>&1 || {
        echo "Error: $cmd is required."
        exit 1
    }
done

# Skip if already extracted
if [[ -d "$DEST" ]]; then
    echo "Destination already exists: $DEST"
    exit 0
fi

# Download
echo "Downloading UKHO S-100 Trial Data..."

curl -fL --retry 3 \
    --progress-bar \
    -o "$ZIP" \
    "$URL"

# Extract
echo "Extracting to $DEST..."

mkdir -p "$DEST"
unzip -q "$ZIP" -d "$DEST"

# Cleanup
rm -f "$ZIP"

echo "Download and extraction complete: $DEST"