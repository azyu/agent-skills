#!/usr/bin/env python3
"""Export a Godot 4 editable TileMap scene scaffold from existing map assets."""

from __future__ import annotations

import argparse
import json
import random
import re
import shutil
from pathlib import Path
from typing import Any

from PIL import Image


LAYER_NAMES = ["Ground", "WaterBridge", "Decor", "EncounterGrassTiles", "Obstacles"]
PIPELINE = "image_gen tileset + prop_pack_3x3 + layered_tilemap + separate_props + trigger_zones + Godot_TileMap"


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_]+", "_", value.strip()).strip("_")
    return slug or "map"


def godot_quote(value: str) -> str:
    return json.dumps(value)


def res_path(path: Path, project_root: Path) -> str:
    return "res://" + path.relative_to(project_root).as_posix()


def validate_tileset(path: Path, tile_size: int) -> dict[str, Any]:
    image = Image.open(path)
    width, height = image.size
    if tile_size <= 0:
        raise ValueError("--tile-size must be positive")
    if width % tile_size != 0 or height % tile_size != 0:
        raise ValueError(
            f"Tileset {path} is {width}x{height}, which is not divisible by tile size {tile_size}."
        )
    return {
        "width": width,
        "height": height,
        "columns": width // tile_size,
        "rows": height // tile_size,
        "tile_size": tile_size,
    }


def load_json(path: Path | None, default: Any) -> Any:
    if not path:
        return default
    return json.loads(path.read_text(encoding="utf-8"))


def rect_shape(name: str, width: int, height: int) -> str:
    return f"""[sub_resource type="RectangleShape2D" id="{name}"]
size = Vector2({float(width):.1f}, {float(height):.1f})
"""


def make_sample_layout(
    *,
    map_width: int,
    map_height: int,
    atlas_columns: int,
    atlas_rows: int,
    theme: str,
    seed: int,
    prop_chance: float,
) -> dict[str, list[dict[str, Any]]]:
    rng = random.Random(seed)
    if theme == "grassland":
        ground_variants = [(0, 0), (1, 0), (2, 0), (7, 0)]
        path_tiles = [(2, 1), (3, 1), (4, 1), (5, 1)] if atlas_rows > 1 else ground_variants
        water_tiles = [(0, 3), (1, 3), (2, 3), (6, 3), (7, 3)] if atlas_rows > 3 else []
        border_tiles = [(6, 7), (7, 7), (4, 7), (5, 7)]
        decor_candidates = [(0, 5), (1, 5), (2, 5), (5, 5), (6, 5), (1, 6), (2, 6), (3, 6), (4, 6)]
    else:
        ground_variants = [(x, 0) for x in range(min(atlas_columns, 8))]
        path_tiles = [(x, 1) for x in range(min(atlas_columns, 8))] if atlas_rows > 1 else ground_variants
        water_tiles = [(x, 2) for x in range(min(atlas_columns, 8))] if atlas_rows > 2 else []
        border_tiles = [(min(atlas_columns - 1, 7), min(atlas_rows - 1, 7))]
        decor_candidates = []
        for row in range(5, min(atlas_rows, 8)):
            decor_candidates.extend((x, row) for x in range(min(atlas_columns, 8)))
        if not decor_candidates:
            decor_candidates = [(x, atlas_rows - 1) for x in range(atlas_columns)]

    ground: list[dict[str, Any]] = []
    water_bridge: list[dict[str, Any]] = []
    decor: list[dict[str, Any]] = []
    encounter_grass: list[dict[str, Any]] = []
    obstacles: list[dict[str, Any]] = []

    center_y = map_height // 2
    stream_x = max(5, map_width // 3)
    path_mask: set[tuple[int, int]] = set()
    if theme == "grassland":
        for x in range(2, map_width - 2):
            y = center_y + round(2.0 * __import__("math").sin(x / 3.2))
            path_mask.add((x, y))
            if x % 5 in {1, 2}:
                path_mask.add((x, y + 1))
        branch_x = map_width * 2 // 3
        for y in range(2, center_y + 1):
            path_mask.add((branch_x, y))
            if y % 4 == 0:
                path_mask.add((branch_x + 1, y))
    river_mask: set[tuple[int, int]] = set()
    if theme == "grassland" and water_tiles:
        for y in range(3, map_height - 3):
            x = stream_x + round(1.2 * __import__("math").sin(y / 2.4))
            river_mask.add((x, y))
            if y % 3 != 0:
                river_mask.add((x + 1, y))
    for y in range(map_height):
        for x in range(map_width):
            ground_tile = ground_variants[0] if rng.random() < 0.72 else rng.choice(ground_variants)
            ground.append({"x": x, "y": y, "atlas": list(ground_tile)})

            on_path = (x, y) in path_mask if theme == "grassland" else abs(y - center_y) <= 1 or abs(x - (map_width * 2 // 3)) <= 1
            if on_path:
                ground[-1]["atlas"] = list(rng.choice(path_tiles))

            on_river = (x, y) in river_mask if theme == "grassland" else water_tiles and abs(x - stream_x) <= 1 and 2 < y < map_height - 3
            if water_tiles and on_river:
                water_bridge.append({"x": x, "y": y, "atlas": list(rng.choice(water_tiles))})

            border = x in {0, map_width - 1} or y in {0, map_height - 1}
            if border:
                obstacles.append({"x": x, "y": y, "atlas": list(rng.choice(border_tiles))})
                continue

            near_path = any((x + dx, y + dy) in path_mask for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            near_river = any((x + dx, y + dy) in river_mask for dx in (-1, 0, 1) for dy in (-1, 0, 1))
            if not on_path and not near_path and not on_river and not near_river and rng.random() < prop_chance:
                decor.append({"x": x, "y": y, "atlas": list(rng.choice(decor_candidates))})

            if theme == "grassland" and not on_path and not near_path and not on_river and rng.random() < 0.018:
                encounter_grass.append({"x": x, "y": y, "atlas": list(rng.choice(ground_variants))})

    return {
        "Ground": ground,
        "WaterBridge": water_bridge,
        "Decor": decor,
        "EncounterGrassTiles": encounter_grass,
        "Obstacles": obstacles,
    }


def write_godot_populate_script(
    *,
    project_root: Path,
    map_name: str,
    tileset_res: str,
    scene_res: str,
    tile_size: int,
    atlas_columns: int,
    atlas_rows: int,
    layout_res: str,
) -> Path:
    tools_dir = project_root / "tools"
    tools_dir.mkdir(parents=True, exist_ok=True)
    script_path = tools_dir / "populate_sample_layout.gd"
    script_path.write_text(
        f'''extends SceneTree

const TILESET_PATH := "{tileset_res}"
const SCENE_PATH := "{scene_res}"
const LAYOUT_PATH := "{layout_res}"
const TILE_SIZE := {tile_size}
const ATLAS_COLUMNS := {atlas_columns}
const ATLAS_ROWS := {atlas_rows}

func _initialize():
\tvar scene: PackedScene = load(SCENE_PATH)
\tif scene == null:
\t\tpush_error("Could not load scene: " + SCENE_PATH)
\t\tquit(1)
\t\treturn
\tvar root: Node = scene.instantiate()
\tvar texture := load(TILESET_PATH)
\tif texture == null:
\t\tpush_error("Could not load tileset texture: " + TILESET_PATH)
\t\tquit(1)
\t\treturn
\tvar source := TileSetAtlasSource.new()
\tsource.texture = texture
\tsource.texture_region_size = Vector2i(TILE_SIZE, TILE_SIZE)
\tfor y in range(ATLAS_ROWS):
\t\tfor x in range(ATLAS_COLUMNS):
\t\t\tsource.create_tile(Vector2i(x, y))
\tvar tile_set := TileSet.new()
\ttile_set.tile_size = Vector2i(TILE_SIZE, TILE_SIZE)
\tvar source_id := tile_set.add_source(source)
\tvar layout_text := FileAccess.get_file_as_string(LAYOUT_PATH)
\tvar layout = JSON.parse_string(layout_text)
\tif typeof(layout) != TYPE_DICTIONARY:
\t\tpush_error("Invalid layout JSON: " + LAYOUT_PATH)
\t\tquit(1)
\t\treturn
\tfor layer_name in layout.keys():
\t\tvar layer = root.get_node_or_null("EditableTileLayers/" + str(layer_name))
\t\tif layer == null:
\t\t\tcontinue
\t\tlayer.tile_set = tile_set
\t\tlayer.clear()
\t\tfor cell in layout[layer_name]:
\t\t\tlayer.set_cell(Vector2i(int(cell["x"]), int(cell["y"])), source_id, Vector2i(int(cell["atlas"][0]), int(cell["atlas"][1])))
\tvar packed := PackedScene.new()
\tvar pack_result := packed.pack(root)
\tif pack_result != OK:
\t\tpush_error("Could not pack scene")
\t\tquit(1)
\t\treturn
\tvar save_result := ResourceSaver.save(packed, SCENE_PATH)
\tif save_result != OK:
\t\tpush_error("Could not save scene: " + str(save_result))
\t\tquit(1)
\t\treturn
\tquit()
''',
        encoding="utf-8",
    )
    return script_path


def build_scene(
    map_name: str,
    tileset_res: str,
    tile_size: int,
    map_width: int,
    map_height: int,
    metadata_res: str,
    props: list[dict[str, Any]],
    blockers: list[dict[str, Any]],
    zones: list[dict[str, Any]],
) -> str:
    lines: list[str] = [
        '[gd_scene load_steps=5 format=3]',
        "",
        f'[ext_resource type="Texture2D" path={godot_quote(tileset_res)} id="1_tileset"]',
        "",
        '[sub_resource type="TileSetAtlasSource" id="TileSetAtlasSource_tileset"]',
        'texture = ExtResource("1_tileset")',
        f"texture_region_size = Vector2i({tile_size}, {tile_size})",
        "",
        '[sub_resource type="TileSet" id="TileSet_tileset"]',
        f"tile_size = Vector2i({tile_size}, {tile_size})",
        'sources/0 = SubResource("TileSetAtlasSource_tileset")',
        "",
        rect_shape("RectangleShape_blocker", tile_size, tile_size).rstrip(),
        "",
        rect_shape("RectangleShape_zone", tile_size * 3, tile_size * 2).rstrip(),
        "",
        f'[node name={godot_quote(map_name)} type="Node2D"]',
        f'metadata/map_name = {godot_quote(map_name)}',
        f"metadata/pipeline = {godot_quote(PIPELINE)}",
        f'metadata/tile_size = {tile_size}',
        f'metadata/map_width_tiles = {map_width}',
        f'metadata/map_height_tiles = {map_height}',
        f'metadata/metadata_json = {godot_quote(metadata_res)}',
        "",
        '[node name="EditableTileLayers" type="Node2D" parent="."]',
        "",
    ]

    for layer in LAYER_NAMES:
        lines.extend(
            [
                f'[node name="{layer}" type="TileMapLayer" parent="EditableTileLayers"]',
                'tile_set = SubResource("TileSet_tileset")',
                "",
            ]
        )

    lines.extend(
        [
            '[node name="YSorted_SeparateProps" type="Node2D" parent="."]',
            "y_sort_enabled = true",
            "",
        ]
    )
    for index, prop in enumerate(props):
        name = slugify(str(prop.get("id", f"prop_{index + 1}")))
        texture = prop.get("texture") or prop.get("image") or prop.get("path")
        x = float(prop.get("x", tile_size * (index + 2)))
        y = float(prop.get("y", tile_size * 4))
        lines.extend(
            [
                f'[node name="{name}" type="Sprite2D" parent="YSorted_SeparateProps"]',
                f"position = Vector2({x:.1f}, {y:.1f})",
                f'metadata/anchor = {godot_quote(str(prop.get("anchor", "center-bottom")))}',
                f"metadata/sort_y = {float(prop.get('sortY', y)):.1f}",
            ]
        )
        if texture:
            lines.append(f'metadata/source_texture = {godot_quote(str(texture))}')
        lines.append("")

    lines.extend(['[node name="Collision" type="Node2D" parent="."]', ""])
    if not blockers:
        blockers = [
            {"id": "north_boundary", "x": map_width * tile_size / 2, "y": tile_size / 2, "w": map_width * tile_size, "h": tile_size},
            {"id": "south_boundary", "x": map_width * tile_size / 2, "y": map_height * tile_size - tile_size / 2, "w": map_width * tile_size, "h": tile_size},
        ]
    for index, blocker in enumerate(blockers):
        name = slugify(str(blocker.get("id", f"blocker_{index + 1}")))
        x = float(blocker.get("x", tile_size))
        y = float(blocker.get("y", tile_size))
        w = float(blocker.get("w", tile_size))
        h = float(blocker.get("h", tile_size))
        lines.extend(
            [
                f'[node name="{name}" type="StaticBody2D" parent="Collision"]',
                f"position = Vector2({x:.1f}, {y:.1f})",
                f"metadata/size = Vector2({w:.1f}, {h:.1f})",
                "",
                f'[node name="CollisionShape2D" type="CollisionShape2D" parent="Collision/{name}"]',
                'shape = SubResource("RectangleShape_blocker")',
                f"scale = Vector2({max(w / tile_size, 0.1):.3f}, {max(h / tile_size, 0.1):.3f})",
                "",
            ]
        )

    lines.extend(['[node name="TriggerZones" type="Node2D" parent="."]', ""])
    if not zones:
        zones = [
            {
                "id": "encounter_grass_01",
                "kind": "encounter_grass",
                "x": tile_size * 5,
                "y": tile_size * 5,
                "w": tile_size * 4,
                "h": tile_size * 3,
                "encounters": ["slime", "wolf"],
            },
            {
                "id": "exit_east",
                "kind": "exit",
                "x": map_width * tile_size - tile_size,
                "y": map_height * tile_size / 2,
                "w": tile_size,
                "h": tile_size * 3,
                "destination": "next_map",
            },
        ]
    for index, zone in enumerate(zones):
        name = slugify(str(zone.get("id", f"zone_{index + 1}")))
        kind = str(zone.get("kind", "trigger"))
        x = float(zone.get("x", tile_size))
        y = float(zone.get("y", tile_size))
        w = float(zone.get("w", tile_size * 2))
        h = float(zone.get("h", tile_size * 2))
        lines.extend(
            [
                f'[node name="{name}" type="Area2D" parent="TriggerZones"]',
                f"position = Vector2({x:.1f}, {y:.1f})",
                f'metadata/kind = {godot_quote(kind)}',
                f'metadata/data = {godot_quote(json.dumps(zone, ensure_ascii=True, sort_keys=True))}',
                "",
                f'[node name="CollisionShape2D" type="CollisionShape2D" parent="TriggerZones/{name}"]',
                'shape = SubResource("RectangleShape_zone")',
                f"scale = Vector2({max(w / (tile_size * 3), 0.1):.3f}, {max(h / (tile_size * 2), 0.1):.3f})",
                "",
            ]
        )

    lines.extend(
        [
            '[node name="DebugPlayer" type="CharacterBody2D" parent="."]',
            f"position = Vector2({tile_size * 2:.1f}, {tile_size * 2:.1f})",
            "",
            '[node name="Camera2D" type="Camera2D" parent="DebugPlayer"]',
            "enabled = true",
            "zoom = Vector2(1.0, 1.0)",
            "",
        ]
    )
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tileset", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--map-name", default="editable_map")
    parser.add_argument("--tile-size", type=int, default=64)
    parser.add_argument("--map-width", type=int, default=20)
    parser.add_argument("--map-height", type=int, default=15)
    parser.add_argument("--props", type=Path, help="Optional props JSON list or object with a props list.")
    parser.add_argument("--zones", type=Path, help="Optional trigger zones JSON list.")
    parser.add_argument("--blockers", type=Path, help="Optional collision blockers JSON list.")
    parser.add_argument("--sample-layout", choices=["none", "grassland"], default="none")
    parser.add_argument("--sample-seed", type=int, default=7)
    parser.add_argument("--sample-prop-chance", type=float, default=0.08)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    tileset_info = validate_tileset(args.tileset, args.tile_size)
    map_name = slugify(args.map_name)
    project_root = args.output_dir.resolve()
    assets_dir = project_root / "assets" / "tilesets"
    scenes_dir = project_root / "scenes"
    data_dir = project_root / "data"
    assets_dir.mkdir(parents=True, exist_ok=True)
    scenes_dir.mkdir(parents=True, exist_ok=True)
    data_dir.mkdir(parents=True, exist_ok=True)

    tileset_dest = assets_dir / f"{map_name}_tileset{args.tileset.suffix.lower() or '.png'}"
    shutil.copy2(args.tileset, tileset_dest)
    tileset_res = res_path(tileset_dest, project_root)
    metadata_path = data_dir / f"{map_name}.metadata.json"
    metadata_res = res_path(metadata_path, project_root)

    props_data = load_json(args.props, [])
    if isinstance(props_data, dict):
        props = list(props_data.get("props", []))
    else:
        props = list(props_data)
    zones = list(load_json(args.zones, []))
    blockers = list(load_json(args.blockers, []))

    scene_res = f"res://scenes/{map_name}.tscn"
    layout_path = data_dir / f"{map_name}.sample-layout.json"
    layout_res = res_path(layout_path, project_root)
    sample_layout: dict[str, list[dict[str, Any]]] | None = None
    if args.sample_layout != "none":
        sample_layout = make_sample_layout(
            map_width=args.map_width,
            map_height=args.map_height,
            atlas_columns=int(tileset_info["columns"]),
            atlas_rows=int(tileset_info["rows"]),
            theme=args.sample_layout,
            seed=args.sample_seed,
            prop_chance=max(0.0, min(1.0, args.sample_prop_chance)),
        )
        layout_path.write_text(json.dumps(sample_layout, indent=2), encoding="utf-8")

    metadata = {
        "map_name": map_name,
        "engine_target": "Godot_TileMap",
        "pipeline": PIPELINE,
        "tile_size": args.tile_size,
        "map_size_tiles": [args.map_width, args.map_height],
        "tileset": {"path": tileset_res, **tileset_info},
        "layers": LAYER_NAMES,
        "sample_layout": {
            "enabled": sample_layout is not None,
            "theme": args.sample_layout,
            "seed": args.sample_seed,
            "prop_chance": max(0.0, min(1.0, args.sample_prop_chance)),
            "path": layout_res if sample_layout is not None else None,
        },
        "props": props,
        "blockers": blockers,
        "zones": zones,
        "debug_spawn": [args.tile_size * 2, args.tile_size * 2],
    }
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    project_file = project_root / "project.godot"
    project_file.write_text(
        "\n".join(
            [
                "; Engine configuration file.",
                "; Generated by generate2dmap export_godot_editable_tilemap.py.",
                "",
                "config_version=5",
                "",
                "[application]",
                f'config/name="{map_name}"',
                f'run/main_scene="{scene_res}"',
                "",
                "[rendering]",
                'renderer/rendering_method="gl_compatibility"',
                "",
            ]
        ),
        encoding="utf-8",
    )

    scene_path = scenes_dir / f"{map_name}.tscn"
    scene_path.write_text(
        build_scene(
            map_name=map_name,
            tileset_res=tileset_res,
            tile_size=args.tile_size,
            map_width=args.map_width,
            map_height=args.map_height,
            metadata_res=metadata_res,
            props=props,
            blockers=blockers,
            zones=zones,
        ),
        encoding="utf-8",
    )

    populate_script = None
    if sample_layout is not None:
        populate_script = write_godot_populate_script(
            project_root=project_root,
            map_name=map_name,
            tileset_res=tileset_res,
            scene_res=scene_res,
            tile_size=args.tile_size,
            atlas_columns=int(tileset_info["columns"]),
            atlas_rows=int(tileset_info["rows"]),
            layout_res=layout_res,
        )

    print(
        json.dumps(
            {
                "project": str(project_file),
                "scene": str(scene_path),
                "metadata": str(metadata_path),
                "sample_layout": str(layout_path) if sample_layout is not None else None,
                "populate_script": str(populate_script) if populate_script else None,
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
