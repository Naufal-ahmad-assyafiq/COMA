#!/usr/bin/env bash

set -e

echo "=========================================="
echo "COMA - Production Build"
echo "=========================================="

echo "[1/4] Upgrading pip..."
python -m pip install --upgrade pip

echo "[2/4] Installing dependencies..."
python -m pip install -r requirements.txt

echo "[3/4] Preparing NLTK data..."
mkdir -p "$NLTK_DATA"

python -m nltk.downloader \
    -d "$NLTK_DATA" \
    punkt \
    punkt_tab

echo "[4/4] Checking dependencies..."
python -m pip check

echo "=========================================="
echo "COMA build completed successfully."
echo "=========================================="