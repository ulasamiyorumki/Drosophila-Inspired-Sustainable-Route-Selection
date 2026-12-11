# Godot Web export

This folder contains the Web export synchronized from `Simulation(2).zip`.

The dashboard iframe loads `index.html?v=20261211-220522`. The HTML uses versioned runtime assets (`route_sim_20261211_220522.js`, `.wasm`, `.pck`) so browsers cannot silently reuse the previous build.

To update this export again, export the Godot project using the Web preset and copy the generated HTML, JS, WASM, PCK, audio worklets, and splash image into this folder. Update the version suffix in `src/main.tsx` and the versioned asset names in `index.html`.
