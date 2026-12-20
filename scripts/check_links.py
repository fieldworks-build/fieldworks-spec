"""Fail if a relative link or image in the repo's Markdown points at nothing.

Checks [text](target) and ![alt](target) in README.md and spec/*.md. Skips
URLs (scheme:...) and pure #anchors; strips a #fragment before checking.

    python scripts/check_links.py
"""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LINK = re.compile(r"!?\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
FENCE = re.compile(r"^(```|~~~).*?^\1", re.M | re.S)


def main() -> int:
    broken = []
    for md in [ROOT / "README.md", *sorted((ROOT / "spec").glob("*.md"))]:
        text = FENCE.sub("", md.read_text())
        for target in LINK.findall(text):
            if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I) or target.startswith("#"):
                continue
            path = target.split("#", 1)[0]
            if not (md.parent / path).exists():
                broken.append(f"{md.relative_to(ROOT)}: {target}")
    for b in broken:
        print(f"broken link: {b}")
    return 1 if broken else 0


if __name__ == "__main__":
    sys.exit(main())
