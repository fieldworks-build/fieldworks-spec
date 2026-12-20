#!/usr/bin/env bash
# Healthy output ends with VERIFY OK. Needs only uv.
#   1. every relative link and image in README.md and spec/*.md resolves
#   2. the PDF builds as CI builds it (build/FieldWorks_Framework_Specification_vdev.pdf)
set -euo pipefail
cd "$(dirname "$0")/.."

echo "== links"
uv run --quiet --no-project python -I scripts/check_links.py
echo "== pdf"
scripts/build-pdf.sh dev

echo "VERIFY OK"
