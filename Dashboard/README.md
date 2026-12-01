# Local route visualization

The dashboard is a single-page composition inspired by the supplied neon dashboard reference. It reads genuine saved ORS snapshots through a read-only local API. It does not call ORS live and does not contain route-selection logic. The M2 model files remain unchanged.

## Versions

- Python 3.12
- Node.js 24
- FastAPI 0.115.12, Uvicorn 0.34.2, Pydantic 2.11.5
- React 18.3.1, Vite 4.5.14, TypeScript 5.7.2, Vitest 0.34.6
- Godot 4.7.2 (standalone 3D visualisation)

## Install and run

From the project root, create a virtual environment and install dashboard dependencies:

```sh
python3.12 -m venv .venv-dashboard
source .venv-dashboard/bin/activate
python -m pip install -r requirements-dashboard.txt
uvicorn Source.API.app:app --reload
```

In another terminal:

```sh
cd Dashboard
npm install
npm run dev
```

Run checks:

```sh
python -m pytest Source/Export/tests -q
cd Dashboard
npm run typecheck
npm run lint
npm test
npm run build
```

The browser dashboard is at `http://localhost:5173`; API health is at `http://localhost:8000/health`. The backend serves files from `docs/dashboard/examples/` and reads SQLite history with read-only access. It exposes no live-ORS route endpoint.

## Saved examples

- `KAGITHANE_MECIDIYEKOY`: Kağıthane Belediyesi–Mecidiyeköy, three ORS alternatives.
- `GAZIANTEP_GARI_IBRAHIMLI`: Gaziantep Garı–İbrahimli, three alternatives.
- `ANKARA_GAR_KIZILAY`: Ankara Garı–Kızılay, three alternatives.

Data were fetched on 28 November 2026 from ORS using the existing project client and are stored in `Source/API/snapshots/`. The dashboard shows the retrieval time and CO2 method. Step speeds are derived from distance and duration, not live traffic measurements. See `../docs/dashboard/contract.md`.

The separate Godot 4 scene displays the ORS geometry as 3D roads, a car driven by a procedurally modelled fly, simple traffic and street scenery. It reads the JSON and does not rerun M2. Run and headless smoke-test commands are in `../Simulation/godot/README.md`. The 2D browser dashboard remains the fallback.

## Atlas Kağıthane 3D web scene

The dashboard opens the saved Atlas University–Mecidiyeköy route by default. After installing the matching Godot 4.7.2 Web export template, build the browser version from the repository root with:

```sh
./scripts/export_godot_web.sh
```

The exported game appears inside the Simulation panel when present; before export, the same panel shows the saved route map. The exported scene is a visualisation only and uses representative (not live) traffic. OpenStreetMap attribution is shown in the scene.
