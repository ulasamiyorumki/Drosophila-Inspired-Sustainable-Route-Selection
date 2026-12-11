# Connectome + Godot update

- The 3D connectome continues to render the supplied 94,032 neuron coordinates.
- The pathway explorer now presents the nine SNN populations as color-coded nodes.
- Recorded spike counts for the selected route control each population's glow intensity.
- The graph remains explicitly class-level; no unsupported mapping from SNN units to individual biological neuron coordinates is implied.
- Godot Web runtime assets were synchronized from the latest `Simulation(2).zip` export and renamed with a build-specific suffix to avoid stale browser cache.
