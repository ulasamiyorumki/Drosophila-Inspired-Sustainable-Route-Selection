#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
GODOT_BIN=${GODOT_BIN:-godot}
mkdir -p "$ROOT/Dashboard/public/godot"
"$GODOT_BIN" --headless --path "$ROOT/Simulation/godot" --editor --quit
"$GODOT_BIN" --headless --path "$ROOT/Simulation/godot" --export-release Web "$ROOT/Dashboard/public/godot/index.html"

python3 - "$ROOT/Dashboard/public/godot/export-manifest.json" <<'PYMANIFEST'
import json, sys
from datetime import datetime, timezone
from pathlib import Path
Path(sys.argv[1]).write_text(json.dumps({"scenario_id":"ATLAS_KAGITHANE_MECIDIYEKOY","built_at":datetime.now(timezone.utc).isoformat(),"renderer":"Godot 4 Web"},indent=2)+"\n",encoding="utf-8")
PYMANIFEST
