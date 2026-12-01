# Godot web build output

Generated Godot export files belong in this folder and are ignored by git (the exported `.wasm`, `.pck`, and `.js` files are build artifacts).

From the repository root run:

```sh
./scripts/export_godot_web.sh
```

The Godot 4.7.2 Web export template must be installed first. The dashboard embeds `index.html` for the Atlas Kağıthane scenario when the export exists; otherwise it keeps the route map fallback visible. This export is single-threaded so ordinary static web hosting does not need cross-origin isolation headers.
