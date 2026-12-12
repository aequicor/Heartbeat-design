"""List MIT components from Bencho's public registry. Filter only on this machine."""

import argparse
import json
import re
import sys
from urllib.request import urlopen

REGISTRY = "https://bencho.dev/r/registry.json"


def free_blocks(items):
    for item in items:
        if not isinstance(item, dict) or item.get("type") != "registry:component":
            continue
        meta = item.get("meta")
        if not isinstance(meta, dict) or meta.get("license") != "MIT":
            continue
        slug = item.get("name")
        if not isinstance(slug, str) or not re.fullmatch(r"[a-z0-9-]+", slug):
            continue
        url = f"https://bencho.dev/blocks/{slug}"
        if meta.get("live") != url:
            continue
        title = item.get("title") or slug
        categories = ", ".join(item.get("categories") or [])
        label = f"{title} ({categories})" if categories else title
        keywords = f"{slug} {label} {item.get('description', '')}".casefold()
        yield keywords, f"{label} | MIT | {url}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", nargs="*", help="English keywords, e.g. search or hover")
    terms = [word.casefold() for word in parser.parse_args().terms]
    try:
        with urlopen(REGISTRY, timeout=15) as response:
            registry = json.load(response)
        if not isinstance(registry, dict) or not isinstance(registry.get("items"), list):
            raise ValueError("Expected a registry with an items list")
        blocks = list(free_blocks(registry["items"]))
        if not blocks:
            raise ValueError("No verified MIT components in the registry")
    except (OSError, ValueError, TypeError) as error:
        sys.exit(f"Bencho registry unavailable: {error}. Check https://github.com/cabralorenzo/bencho")

    matches = [line for keys, line in blocks if all(term in keys for term in terms)]
    print("\n".join(matches) or "No matching MIT components. Try fewer keywords.")


if __name__ == "__main__":
    main()
