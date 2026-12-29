# Godot Editable TileMap Contract

Use this contract when the user asks for a Godot-editable 2D RPG map, editable TileMap, Godot TileMap export, or a map that can be opened and adjusted in Godot.

## Pipeline

Use:

```text
image_gen tileset + prop_pack_3x3 + layered_tilemap + separate_props + trigger_zones + Godot_TileMap
```

Do not flatten the final result into one background image. Generate or reuse the visual tileset and prop sprites first, then wire them into editable Godot scene files.

## Asset Boundaries

- Put repeatable terrain, paths, water, floors, walls, bridges, and simple obstacle tiles in the tileset atlas.
- Put large trees, rocks, signs, crates, barrels, pillars, ruin pieces, hero objects, and tall occluders under separate `Sprite2D` props.
- Put encounter grass and transition volumes in `Area2D` zones, even when they also have visible tile/prop art.
- Put blockers and map boundaries in `StaticBody2D`, not inferred from pixels.

## Required Godot Nodes

Target Godot 4.x. A generated scene should include:

- Root `Node2D`
- `EditableTileLayers`
  - `Ground` `TileMapLayer`
  - `WaterBridge` `TileMapLayer`
  - `Decor` `TileMapLayer`
  - `EncounterGrassTiles` `TileMapLayer`
  - `Obstacles` `TileMapLayer`
- `YSorted_SeparateProps` with independent `Sprite2D` props
- `Collision` with `StaticBody2D` blockers for boundaries, water, cliffs, and prop bases
- `TriggerZones`
  - encounter grass `Area2D` zones with encounter-table metadata
  - exit `Area2D` zones with destination metadata
- `DebugPlayer` `CharacterBody2D`
  - child `Camera2D`

## Metadata

Write `data/<name>.metadata.json` with:

- map name, tile size, map dimensions, engine target, and pipeline
- tileset path using a Godot `res://` path
- layer names
- prop entries with id, texture, position, size, anchor, and y-sort value
- collision blocker rectangles
- trigger zones with kind, rectangle, and metadata
- debug spawn point

## Script

Use `scripts/export_godot_editable_tilemap.py` after assets exist. The script is wiring only: it copies image-generated or user-supplied assets into a Godot project folder and emits `project.godot`, `.tscn`, metadata JSON, and sample layer metadata. It must not procedurally draw final visual art.

Validate that the tileset dimensions divide cleanly by the tile size before exporting. If generated art is off-grid, crop/resize usable cells into a normalized atlas first and record the normalization in metadata.
