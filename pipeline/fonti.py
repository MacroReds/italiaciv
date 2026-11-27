"""FONTI.md – the list of data sources in plain Italian, generated from web/data/sources.json.

sources.json is written by the catalog builder from each source's SourceInfo and its download manifest, so this
file always matches what the pipeline really downloaded: URL, date retrieved and licence of every raw file used.

    uv run python -m pipeline.fonti        # → FONTI.md at the repo root
"""

from __future__ import annotations

import json
import sys

from .core.paths import ROOT, WEB_DATA

OUT = ROOT / "FONTI.md"


def render(sources: list[dict]) -> str:
    used = [s for s in sources if s.get("files")]
    lines = [
        "# Fonti dei dati",
        "",
        "Generato da `uv run python -m pipeline.fonti` a partire da `web/data/sources.json` (registro delle fonti più "
        "i manifest dei download). Non modificare a mano: rigenerare dopo ogni `pipeline fetch`/`process`.",
        "",
        f"{len(used)} fonti usate, {sum(len(s['files']) for s in used)} file scaricati.",
        "",
    ]
    for s in sorted(used, key=lambda s: s["id"]):
        lines += [
            f"## {s['title']} (`{s['id']}`)",
            "",
            f"- **Editore:** {s['publisher']}",
            f"- **Pagina:** {s['homepage']}",
            f"- **Licenza:** {s['license']}",
            f"- **Edizione:** {s.get('vintage') or '—'}",
            f"- **Serve per:** {'; '.join(s.get('used_for') or []) or '—'}",
            "",
            "| File | URL | Scaricato il | Byte |",
            "|---|---|---|---|",
        ]
        for f in s["files"]:
            lines.append(f"| `{f['file']}` | {f['url']} | {f['retrieved'][:10]} | {f['bytes']:,} |".replace(",", "."))
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    path = WEB_DATA / "sources.json"
    if not path.exists():
        print(f"{path} missing: run `uv run python -m pipeline build catalog` first", file=sys.stderr)
        return 1
    OUT.write_text(render(json.loads(path.read_text(encoding="utf-8"))), encoding="utf-8")
    print(f"wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
