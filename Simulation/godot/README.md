# Atlas Kağıthane 3D route scene

Godot displays a saved OpenRouteService route that starts next to the İstanbul Atlas Üniversitesi Vadi Campus and continues toward Mecidiyeköy. It does not run M2 again or alter route scores.

The scene builds the selected route, nearby side roads, and building footprints from the bundled OpenStreetMap extract. It adds a small, stylized Atlas campus based on the supplied reference photos, visible school/health-service markers, eight representative traffic cars, and the fly-driven car. The campus is an approximate procedural illustration, not an architectural replica. Traffic is illustrative and not live. Building heights without OSM height/level data are approximate. OSM attribution appears in the scene.

## Open the desktop version

Open `Simulation/godot/project.godot` in Godot 4.7.2 and press **Run**. The project has a bundled default route, so no file selection or extra input is needed. To open another saved route, run Godot with its JSON path:

```sh
godot --path Simulation/godot -- "/absolute/path/to/scenario.json"
```

Playback includes pause/play, restart, 1x / 5x / 20x / 60x speed and a follow/overview camera. Displayed vehicle speeds are derived from saved route steps, not measured or live traffic speeds.

## Dashboard web version

The project includes a single-threaded Godot Web preset. Install the matching Godot 4.7.2 Web export template once, then from the repository root run:

```sh
./scripts/export_godot_web.sh
```

The script writes the web build to `Dashboard/public/godot/`. Open the dashboard normally; the Atlas Kağıthane scenario embeds the 3D build in its Simulation panel. Other scenarios use the 2D route-map fallback. Exported web binaries are generated files and are intentionally not tracked by git.

## Route check

```sh
godot --headless --path Simulation/godot -- --smoke-test
```

The built-in check reports `SMOKE PASS` when route-step distance is within 5% of the saved route distance and the simulated car reaches the final waypoint. The Atlas route passes this check.
