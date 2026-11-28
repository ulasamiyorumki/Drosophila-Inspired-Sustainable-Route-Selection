# Godot 4 route visualisation

The scene reads one dashboard contract JSON and adds no route selection or model logic. It draws the saved route geometry as road ribbons, shows other candidate routes on the minimap, animates a low-poly car with a procedural Drosophila pilot, and adds simple generated street scenery and traffic. All meshes and materials are created in code; no downloaded 3D assets are used.

## Run

From the repository root, with Godot 4 installed:

```sh
godot --path Simulation/godot -- /absolute/path/to/docs/dashboard/examples/kagithane_mecidiyekoy.json
```

If no scenario path is supplied, the scene loads the saved Kağıthane–Mecidiyeköy example. Playback controls include pause/play, restart, 1x / 5x / 20x / 60x speed and follow/overview camera. The displayed speed comes from saved step distance and duration, not live traffic.

## Headless data/path smoke check

```sh
godot --headless --path Simulation/godot -- --smoke-test /absolute/path/to/docs/dashboard/examples/kagithane_mecidiyekoy.json
```

Expected output starts with `SMOKE PASS` when step distance differs from the ORS route total by no more than 5% and the final route waypoint is reached. Godot 4.7.2 was used to open the desktop scene and run this check against all three saved examples: Kağıthane–Mecidiyeköy, Gaziantep Garı–İbrahimli, and Ankara Garı–Kızılay. All three passed.
