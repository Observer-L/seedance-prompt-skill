"""Parametric blocky articulated pre-viz mannequin & scene builder for Blender.

Designed for generating clean, fast, Seedance 2.0 (即梦AI) ready pre-viz
white-model / color-coded mannequin videos via headless Blender (3.6 / 4.x / 5.x).

Coordinate convention:
    +Y : Character forward (visor & chest marker face +Y)
    +X : Character's right
    +Z : Up (ground plane at Z = 0.0)
"""

from __future__ import annotations

import math
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

import bpy
from mathutils import Vector

# ---------------------------------------------------------------------------
# Color presets (sRGB hex)
# ---------------------------------------------------------------------------

COLOR_PRESETS: Dict[str, str] = {
    "white": "#DCDEE4",
    "clay": "#DAD6CF",
    "grey": "#B6BCC6",
    "gray": "#B6BCC6",
    "red": "#E84530",       # Reference Figure 1 coral red
    "coral": "#E84530",
    "blue": "#2B6CB0",
    "cobalt": "#1F4ED8",
    "yellow": "#E8B72A",
    "green": "#2E9E6B",
    "orange": "#EB7B27",
    "purple": "#7C52B5",
    "pink": "#E05D8E",
    "cyan": "#20A4B5",
    "charcoal": "#2B303A",
    "navy": "#0F2458",      # Reference Figure 1 visor/chest accent
    "black": "#181B22",
}

# High-contrast fallback order for multi-character scenes (prevents Seedance clone confusion)
DISTINCT_CHARACTER_PALETTE: List[str] = [
    "red",
    "blue",
    "yellow",
    "green",
    "purple",
    "orange",
    "cyan",
    "pink",
    "white",
    "charcoal",
]


def _color_to_srgb_tuple(color: Union[str, Sequence[float]]) -> Tuple[float, float, float]:
    if isinstance(color, str):
        key = color.strip().lower()
        hex_str = COLOR_PRESETS.get(key, color.strip())
        if hex_str.startswith("#"):
            hex_str = hex_str[1:]
        if len(hex_str) == 3:
            hex_str = "".join(ch * 2 for ch in hex_str)
        if len(hex_str) != 6:
            raise ValueError(f"Unsupported color specification: {color!r}")
        return (
            int(hex_str[0:2], 16) / 255.0,
            int(hex_str[2:4], 16) / 255.0,
            int(hex_str[4:6], 16) / 255.0,
        )
    vals = [float(v) for v in list(color)[:3]]
    if max(vals) > 1.0:
        vals = [v / 255.0 for v in vals]
    return (vals[0], vals[1], vals[2])


def color_srgb_distance(
    c1: Union[str, Sequence[float]],
    c2: Union[str, Sequence[float]],
) -> float:
    """Euclidean distance in sRGB [0, 1]^3 space for distinct-color checks."""
    a = _color_to_srgb_tuple(c1)
    b = _color_to_srgb_tuple(c2)
    return math.sqrt((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2 + (a[2] - b[2]) ** 2)


def pick_distinct_color(
    used_colors: Sequence[Union[str, Sequence[float]]],
    min_distance: float = 0.22,
) -> str:
    """Pick a high-contrast preset color clearly distinct from all `used_colors`."""
    for cand in DISTINCT_CHARACTER_PALETTE:
        if all(color_srgb_distance(cand, u) >= min_distance for u in used_colors):
            return cand
    # If >10 characters exceed the preset palette, pick the preset maximizing min distance
    best = DISTINCT_CHARACTER_PALETTE[0]
    best_dist = -1.0
    for cand in DISTINCT_CHARACTER_PALETTE:
        d = min((color_srgb_distance(cand, u) for u in used_colors), default=1.0)
        if d > best_dist:
            best_dist = d
            best = cand
    return best


def ensure_distinct_character_colors(
    characters: List[dict],
    min_distance: float = 0.22,
) -> List[Tuple[str, Union[str, Sequence[float]], str]]:
    """Enforce distinct high-contrast colors across all characters in a multi-actor scene.

    Mutates character dicts in place when duplicates or overly similar colors are
    detected, preventing Seedance 2.0 from confusing distinct actors as clones.
    Returns a list of (actor_name, old_color, new_color) reassignments made.
    """
    if len(characters) <= 1:
        return []
    used: List[Union[str, Sequence[float]]] = []
    reassigned: List[Tuple[str, Union[str, Sequence[float]], str]] = []
    for idx, ch in enumerate(characters):
        name = str(ch.get("name", f"Actor_{idx + 1}"))
        raw_color = ch.get("color", "white")
        if any(color_srgb_distance(raw_color, u) < min_distance for u in used):
            new_color = pick_distinct_color(used, min_distance=min_distance)
            ch["color"] = new_color
            # Reset auto-accent if it would clash with the newly assigned body color
            if "accent_color" not in ch or ch["accent_color"] is None:
                ch["accent_color"] = pick_default_accent(new_color)
            reassigned.append((name, raw_color, new_color))
            used.append(new_color)
        else:
            used.append(raw_color)
    return reassigned


def srgb_channel_to_linear(c: float) -> float:
    if c <= 0.04045:
        return c / 12.92
    return ((c + 0.055) / 1.055) ** 2.4


def parse_color(color: Union[str, Sequence[float]]) -> Tuple[float, float, float, float]:
    """Convert preset name, '#RRGGBB' hex, or (r, g, b[, a]) to linear RGBA."""
    if isinstance(color, str):
        key = color.strip().lower()
        hex_str = COLOR_PRESETS.get(key, color.strip())
        if hex_str.startswith("#"):
            hex_str = hex_str[1:]
        if len(hex_str) == 3:
            hex_str = "".join(ch * 2 for ch in hex_str)
        if len(hex_str) != 6:
            raise ValueError(f"Unsupported color specification: {color!r}")
        r = int(hex_str[0:2], 16) / 255.0
        g = int(hex_str[2:4], 16) / 255.0
        b = int(hex_str[4:6], 16) / 255.0
        return (
            srgb_channel_to_linear(r),
            srgb_channel_to_linear(g),
            srgb_channel_to_linear(b),
            1.0,
        )
    vals = list(color)
    if len(vals) == 3:
        vals.append(1.0)
    if max(vals[:3]) > 1.0:
        vals = [v / 255.0 for v in vals[:3]] + [vals[3]]
    return (
        srgb_channel_to_linear(float(vals[0])),
        srgb_channel_to_linear(float(vals[1])),
        srgb_channel_to_linear(float(vals[2])),
        float(vals[3]),
    )


def pick_default_accent(body_color: Union[str, Sequence[float]]) -> str:
    """Choose a high-contrast visor/chest strip color (default deep navy like Fig 1)."""
    if isinstance(body_color, str) and body_color.strip().lower() in ("navy", "cobalt", "blue", "black", "charcoal"):
        return "#F2F4F8"
    return "#0F2458"


# ---------------------------------------------------------------------------
# Scene & material helpers
# ---------------------------------------------------------------------------


def reset_scene() -> None:
    """Clear all objects, meshes, materials, cameras, and lights."""
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_matte_material(
    name: str,
    color: Union[str, Sequence[float]],
    roughness: float = 0.85,
) -> bpy.types.Material:
    """Create a clean matte flat-shaded material compatible with Blender 3.x–5.x."""
    mat = bpy.data.materials.get(name)
    if mat is None:
        mat = bpy.data.materials.new(name=name)
    rgba = parse_color(color)
    mat.diffuse_color = rgba  # Used by Workbench & viewport
    if hasattr(mat, "use_nodes"):
        mat.use_nodes = True
    nt = mat.node_tree
    if nt is not None:
        bsdf = None
        for node in nt.nodes:
            if node.type == "BSDF_PRINCIPLED":
                bsdf = node
                break
        if bsdf is None:
            nt.nodes.clear()
            bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
            out = nt.nodes.new("ShaderNodeOutputMaterial")
            nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        bsdf.inputs["Base Color"].default_value = rgba
        if "Roughness" in bsdf.inputs:
            bsdf.inputs["Roughness"].default_value = roughness
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.15
        elif "Specular" in bsdf.inputs:
            bsdf.inputs["Specular"].default_value = 0.15
    return mat


def _set_flat_shading(obj: bpy.types.Object) -> None:
    mesh = obj.data
    if isinstance(mesh, bpy.types.Mesh):
        for poly in mesh.polygons:
            poly.use_smooth = False


def _add_box(
    name: str,
    size: Tuple[float, float, float],
    center: Tuple[float, float, float],
    material: bpy.types.Material,
    parent: bpy.types.Object,
) -> bpy.types.Object:
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    obj.location = center
    obj.parent = parent
    obj.data.materials.append(material)
    _set_flat_shading(obj)
    return obj


def _add_empty(
    name: str,
    location: Tuple[float, float, float],
    parent: Optional[bpy.types.Object] = None,
    hide_in_viewport: bool = True,
) -> bpy.types.Object:
    empty = bpy.data.objects.new(name, None)
    empty.empty_display_type = "PLAIN_AXES"
    empty.empty_display_size = 0.015
    empty.location = location
    bpy.context.scene.collection.objects.link(empty)
    if parent is not None:
        empty.parent = parent
    if hide_in_viewport:
        empty.hide_viewport = True
    return empty


# ---------------------------------------------------------------------------
# Blocky articulated mannequin builder (Reference Figure 1 style)
# ---------------------------------------------------------------------------


def create_blocky_character(
    name: str = "Actor",
    height_m: float = 1.75,
    color: Union[str, Sequence[float]] = "white",
    accent_color: Optional[Union[str, Sequence[float]]] = None,
    joint_color: Union[str, Sequence[float]] = "#1B1E26",
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    facing_deg: float = 0.0,
) -> Dict[str, object]:
    """Create a parametric blocky articulated mannequin normalized to `height_m`.

    Total standing height from sole (Z=0) to head crown equals `height_m`.
    Returns a rig dictionary containing joint empties and metadata.
    """
    H = float(height_m)
    if H <= 0.1:
        raise ValueError(f"height_m must be > 0.1, got {height_m}")

    if accent_color is None:
        accent_color = pick_default_accent(color)

    mat_body = make_matte_material(f"{name}_BodyMat", color, roughness=0.84)
    mat_accent = make_matte_material(f"{name}_AccentMat", accent_color, roughness=0.72)
    mat_joint = make_matte_material(f"{name}_JointMat", joint_color, roughness=0.90)

    # Exact proportion constants (sum to 1.000 * H from sole to crown):
    boot_h = 0.100 * H         # Z: 0.000 -> 0.100 H
    shin_len = 0.210 * H       # Z: 0.100 -> 0.310 H
    thigh_len = 0.220 * H      # Z: 0.310 -> 0.530 H (hip pivot at 0.530 H)
    hip_z = boot_h + shin_len + thigh_len  # 0.530 H
    seam = 0.006 * H

    torso_w = 0.212 * H
    torso_d = 0.124 * H
    torso_h = 0.292 * H        # Z: 0.536 -> 0.828 H

    head_d = 0.166 * H         # Z: 0.834 -> 1.000 H
    head_r = head_d / 2.0

    uarm_w = 0.066 * H
    uarm_d = 0.066 * H
    uarm_len = 0.158 * H
    farm_w = 0.062 * H
    farm_d = 0.062 * H
    farm_len = 0.148 * H
    hand_w = 0.058 * H
    hand_d = 0.058 * H
    hand_len = 0.064 * H

    thigh_w = 0.078 * H
    thigh_d = 0.082 * H
    shin_w = 0.074 * H
    shin_d = 0.078 * H
    boot_w = 0.082 * H
    boot_heel_d = 0.092 * H
    boot_toe_d = 0.070 * H
    boot_toe_h = 0.048 * H

    # Hierarchy root on ground (Z = 0)
    root = _add_empty(f"{name}_Root", location)
    root.rotation_euler = (0.0, 0.0, math.radians(facing_deg))

    # Pelvis / Torso pivot at hip height
    pelvis = _add_empty(f"{name}_Pelvis", (0.0, 0.0, hip_z), parent=root)

    # Torso block + front chest/belly orientation strip
    torso_center_z = seam + torso_h / 2.0
    _add_box(
        f"{name}_Torso",
        (torso_w, torso_d, torso_h),
        (0.0, 0.0, torso_center_z),
        mat_body,
        parent=pelvis,
    )
    # Dark front orientation stripe (matches Figure 1 torso rectangle)
    stripe_w = torso_w * 0.48
    stripe_h = torso_h * 0.16
    stripe_d = 0.012 * H
    _add_box(
        f"{name}_ChestStripe",
        (stripe_w, stripe_d, stripe_h),
        (0.0, torso_d / 2.0 + stripe_d * 0.35, seam + torso_h * 0.36),
        mat_accent,
        parent=pelvis,
    )

    # Subtle dark waist/neck connectors
    _add_box(
        f"{name}_NeckJoint",
        (0.055 * H, 0.055 * H, seam * 2.2),
        (0.0, 0.0, seam + torso_h + seam * 0.5),
        mat_joint,
        parent=pelvis,
    )

    # Head pivot + low-poly faceted UV sphere + horizontal front visor strip
    head_pivot = _add_empty(f"{name}_Head", (0.0, 0.0, seam + torso_h + seam), parent=pelvis)
    bpy.ops.mesh.primitive_uv_sphere_add(
        segments=12,
        ring_count=8,
        radius=head_r,
        location=(0.0, 0.0, 0.0),
    )
    head_obj = bpy.context.active_object
    head_obj.name = f"{name}_HeadMesh"
    head_obj.location = (0.0, 0.0, head_r)
    head_obj.parent = head_pivot
    head_obj.data.materials.append(mat_body)
    head_obj.data.materials.append(mat_accent)
    _set_flat_shading(head_obj)

    # Color the front eye-band facets directly on the low-poly sphere (exact Fig 1 flush visor!)
    for poly in head_obj.data.polygons:
        c = poly.center
        if c.y > head_r * 0.45 and abs(c.x) < head_r * 0.78 and (-head_r * 0.02) <= c.z <= (head_r * 0.42):
            poly.material_index = 1

    joints: Dict[str, bpy.types.Object] = {
        "root": root,
        "pelvis": pelvis,
        "head": head_pivot,
    }

    # Arms (L = -X, R = +X when facing +Y)
    shoulder_z = seam + torso_h - uarm_w * 0.45
    shoulder_x_offset = torso_w / 2.0 + uarm_w / 2.0 + seam * 0.7

    for side, sign in (("L", -1.0), ("R", 1.0)):
        sh = _add_empty(
            f"{name}_Shoulder_{side}",
            (sign * shoulder_x_offset, 0.0, shoulder_z),
            parent=pelvis,
        )
        # Shoulder dark joint connector (recessed cleanly inside seam)
        _add_box(
            f"{name}_ShoulderSeam_{side}",
            (seam * 1.8, uarm_d * 0.52, uarm_w * 0.52),
            (-sign * (uarm_w / 2.0 + seam * 0.35), 0.0, -uarm_w * 0.25),
            mat_joint,
            parent=sh,
        )
        # Upper arm
        _add_box(
            f"{name}_UpperArm_{side}",
            (uarm_w, uarm_d, uarm_len - seam),
            (0.0, 0.0, -(uarm_len - seam) / 2.0),
            mat_body,
            parent=sh,
        )
        # Elbow pivot + dark seam
        el = _add_empty(f"{name}_Elbow_{side}", (0.0, 0.0, -uarm_len), parent=sh)
        _add_box(
            f"{name}_ElbowSeam_{side}",
            (farm_w * 0.84, farm_d * 0.84, seam * 2.2),
            (0.0, 0.0, 0.0),
            mat_joint,
            parent=el,
        )
        # Forearm
        _add_box(
            f"{name}_Forearm_{side}",
            (farm_w, farm_d, farm_len - seam),
            (0.0, 0.0, -seam * 0.5 - (farm_len - seam) / 2.0),
            mat_body,
            parent=el,
        )
        # Wrist pivot + hand block
        wr = _add_empty(f"{name}_Wrist_{side}", (0.0, 0.0, -farm_len), parent=el)
        _add_box(
            f"{name}_WristSeam_{side}",
            (hand_w * 0.84, hand_d * 0.84, seam * 2.0),
            (0.0, 0.0, 0.0),
            mat_joint,
            parent=wr,
        )
        _add_box(
            f"{name}_Hand_{side}",
            (hand_w, hand_d, hand_len - seam * 0.5),
            (0.0, 0.0, -seam * 0.4 - (hand_len - seam * 0.5) / 2.0),
            mat_body,
            parent=wr,
        )
        joints[f"shoulder_{side}"] = sh
        joints[f"elbow_{side}"] = el
        joints[f"wrist_{side}"] = wr

    # Legs (L = -X, R = +X)
    hip_x_offset = 0.056 * H
    for side, sign in (("L", -1.0), ("R", 1.0)):
        hp = _add_empty(
            f"{name}_Hip_{side}",
            (sign * hip_x_offset, 0.0, 0.0),
            parent=pelvis,
        )
        _add_box(
            f"{name}_HipSeam_{side}",
            (thigh_w * 0.82, thigh_d * 0.82, seam * 2.4),
            (0.0, 0.0, 0.0),
            mat_joint,
            parent=hp,
        )
        _add_box(
            f"{name}_Thigh_{side}",
            (thigh_w, thigh_d, thigh_len - seam),
            (0.0, 0.0, -seam * 0.4 - (thigh_len - seam) / 2.0),
            mat_body,
            parent=hp,
        )
        kn = _add_empty(f"{name}_Knee_{side}", (0.0, 0.0, -thigh_len), parent=hp)
        _add_box(
            f"{name}_KneeSeam_{side}",
            (shin_w * 0.84, shin_d * 0.84, seam * 2.2),
            (0.0, 0.0, 0.0),
            mat_joint,
            parent=kn,
        )
        _add_box(
            f"{name}_Shin_{side}",
            (shin_w, shin_d, shin_len - seam),
            (0.0, 0.0, -seam * 0.4 - (shin_len - seam) / 2.0),
            mat_body,
            parent=kn,
        )
        an = _add_empty(f"{name}_Ankle_{side}", (0.0, 0.0, -shin_len), parent=kn)
        _add_box(
            f"{name}_AnkleSeam_{side}",
            (shin_w * 0.84, shin_d * 0.84, seam * 2.0),
            (0.0, 0.0, 0.0),
            mat_joint,
            parent=an,
        )
        # L-shaped blocky boot (matches Figure 1 silhouette; sole sits exactly at -boot_h)
        heel_h = boot_h - seam * 0.4
        _add_box(
            f"{name}_BootHeel_{side}",
            (boot_w, boot_heel_d, heel_h),
            (0.0, -0.004 * H, -boot_h + heel_h / 2.0),
            mat_body,
            parent=an,
        )
        _add_box(
            f"{name}_BootToe_{side}",
            (boot_w, boot_toe_d, boot_toe_h),
            (0.0, -0.004 * H + boot_heel_d / 2.0 + boot_toe_d / 2.0 - 0.004 * H, -boot_h + boot_toe_h / 2.0),
            mat_body,
            parent=an,
        )
        joints[f"hip_{side}"] = hp
        joints[f"knee_{side}"] = kn
        joints[f"ankle_{side}"] = an

    return {
        "name": name,
        "height_m": H,
        "hip_z": hip_z,
        "joints": joints,
        "materials": {
            "body": mat_body,
            "accent": mat_accent,
            "joint": mat_joint,
        },
    }


# ---------------------------------------------------------------------------
# Intuitive keyframe posing & motion presets
# ---------------------------------------------------------------------------


def pose_character(
    rig: Dict[str, object],
    frame: int,
    *,
    root_loc: Optional[Tuple[float, float, float]] = None,
    facing_deg: Optional[float] = None,
    pelvis_z_offset: Optional[float] = None,
    torso_pitch: Optional[float] = None,
    torso_yaw: Optional[float] = None,
    torso_roll: Optional[float] = None,
    head_pitch: Optional[float] = None,
    head_yaw: Optional[float] = None,
    head_roll: Optional[float] = None,
    shoulder_L_pitch: Optional[float] = None,
    shoulder_R_pitch: Optional[float] = None,
    shoulder_L_roll: Optional[float] = None,
    shoulder_R_roll: Optional[float] = None,
    elbow_L_bend: Optional[float] = None,
    elbow_R_bend: Optional[float] = None,
    hip_L_pitch: Optional[float] = None,
    hip_R_pitch: Optional[float] = None,
    knee_L_bend: Optional[float] = None,
    knee_R_bend: Optional[float] = None,
    ankle_L_pitch: Optional[float] = None,
    ankle_R_pitch: Optional[float] = None,
) -> None:
    """Keyframe intuitive human-readable angles (in degrees) on `rig` at `frame`.

    Sign conventions (character facing +Y):
      - torso_pitch: + leans forward, - leans backward
      - head_pitch: + nods down, - looks up; head_yaw: + turns left, - turns right
      - shoulder_*_pitch: + swings arm forward (+Y), - backward (-Y)
      - shoulder_*_roll: + lifts arm outward away from torso (mirrored automatically for L/R)
      - elbow_*_bend: + bends forearm forward/up naturally (0 = straight)
      - hip_*_pitch: + swings leg forward (+Y), - backward (-Y)
      - knee_*_bend: + bends shin backward naturally (0 = straight)
      - ankle_*_pitch: + toes up, - toes down
    """
    joints: Dict[str, bpy.types.Object] = rig["joints"]  # type: ignore[assignment]
    hip_z: float = rig["hip_z"]  # type: ignore[assignment]

    root = joints["root"]
    if root_loc is not None:
        root.location = root_loc
        root.keyframe_insert(data_path="location", frame=frame)
    if facing_deg is not None:
        root.rotation_euler[2] = math.radians(facing_deg)
        root.keyframe_insert(data_path="rotation_euler", frame=frame)

    pelvis = joints["pelvis"]
    if pelvis_z_offset is not None:
        pelvis.location[2] = hip_z + pelvis_z_offset
        pelvis.keyframe_insert(data_path="location", frame=frame)
    if any(v is not None for v in (torso_pitch, torso_yaw, torso_roll)):
        if torso_pitch is not None:
            pelvis.rotation_euler[0] = -math.radians(torso_pitch)
        if torso_roll is not None:
            pelvis.rotation_euler[1] = math.radians(torso_roll)
        if torso_yaw is not None:
            pelvis.rotation_euler[2] = math.radians(torso_yaw)
        pelvis.keyframe_insert(data_path="rotation_euler", frame=frame)

    head = joints["head"]
    if any(v is not None for v in (head_pitch, head_yaw, head_roll)):
        if head_pitch is not None:
            head.rotation_euler[0] = -math.radians(head_pitch)
        if head_roll is not None:
            head.rotation_euler[1] = math.radians(head_roll)
        if head_yaw is not None:
            head.rotation_euler[2] = math.radians(head_yaw)
        head.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Shoulders
    for side, sign, pitch, roll in (
        ("L", 1.0, shoulder_L_pitch, shoulder_L_roll),
        ("R", -1.0, shoulder_R_pitch, shoulder_R_roll),
    ):
        if pitch is not None or roll is not None:
            sh = joints[f"shoulder_{side}"]
            if pitch is not None:
                sh.rotation_euler[0] = math.radians(pitch)
            if roll is not None:
                sh.rotation_euler[1] = sign * math.radians(roll)
            sh.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Elbows
    for side, bend in (("L", elbow_L_bend), ("R", elbow_R_bend)):
        if bend is not None:
            el = joints[f"elbow_{side}"]
            el.rotation_euler[0] = math.radians(max(0.0, bend))
            el.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Hips
    for side, pitch in (("L", hip_L_pitch), ("R", hip_R_pitch)):
        if pitch is not None:
            hp = joints[f"hip_{side}"]
            hp.rotation_euler[0] = math.radians(pitch)
            hp.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Knees
    for side, bend in (("L", knee_L_bend), ("R", knee_R_bend)):
        if bend is not None:
            kn = joints[f"knee_{side}"]
            kn.rotation_euler[0] = -math.radians(max(0.0, bend))
            kn.keyframe_insert(data_path="rotation_euler", frame=frame)

    # Ankles
    for side, pitch in (("L", ankle_L_pitch), ("R", ankle_R_pitch)):
        if pitch is not None:
            an = joints[f"ankle_{side}"]
            an.rotation_euler[0] = math.radians(pitch)
            an.keyframe_insert(data_path="rotation_euler", frame=frame)


def animate_walk(
    rig: Dict[str, object],
    start_frame: int,
    end_frame: int,
    *,
    fps: int = 24,
    speed_mps: Optional[float] = None,
    step_hz: float = 1.65,
    stride_deg: float = 28.0,
    arm_swing_deg: float = 24.0,
    in_place: bool = False,
    start_loc: Optional[Tuple[float, float, float]] = None,
    facing_deg: Optional[float] = None,
) -> None:
    """Apply a clean natural bipedal walk cycle (stride silhouette matches Fig 1)."""
    H: float = rig["height_m"]  # type: ignore[assignment]
    root: bpy.types.Object = rig["joints"]["root"]  # type: ignore[index]
    loc0 = Vector(start_loc if start_loc is not None else root.location)
    yaw_rad = math.radians(facing_deg) if facing_deg is not None else root.rotation_euler[2]
    forward = Vector((-math.sin(yaw_rad), math.cos(yaw_rad), 0.0))

    if speed_mps is None:
        # Proportionally matched stride velocity to avoid noticeable foot skating
        speed_mps = 0.68 * H * (step_hz / 1.65)

    # Sample every 3 frames (or exact endpoints) for crisp smooth motion
    frames = list(range(start_frame, end_frame + 1, 3))
    if frames[-1] != end_frame:
        frames.append(end_frame)

    for f in frames:
        t = (f - start_frame) / float(fps)
        phase = 2.0 * math.pi * (step_hz / 2.0) * t  # full L+R cycle = step_hz / 2
        s = math.sin(phase)
        c = math.cos(phase)

        # Legs counter-phase
        hip_L = stride_deg * s
        hip_R = -stride_deg * s
        knee_L = max(0.0, 26.0 * (-c)) + 4.0
        knee_R = max(0.0, 26.0 * (c)) + 4.0
        ankle_L = -8.0 * s
        ankle_R = 8.0 * s

        # Arms opposite to legs
        sh_L = -arm_swing_deg * s
        sh_R = arm_swing_deg * s
        el_L = 14.0 + max(0.0, 14.0 * (-s))
        el_R = 14.0 + max(0.0, 14.0 * s)

        # Subtle vertical bob & torso counter-twist
        bob = -0.018 * H * (1.0 - abs(c))
        torso_yaw = 5.0 * s

        cur_loc = loc0 if in_place else (loc0 + forward * (speed_mps * t))
        pose_character(
            rig,
            f,
            root_loc=(cur_loc.x, cur_loc.y, cur_loc.z),
            facing_deg=math.degrees(yaw_rad),
            pelvis_z_offset=bob,
            torso_pitch=4.0,
            torso_yaw=torso_yaw,
            head_yaw=-torso_yaw * 0.6,
            shoulder_L_pitch=sh_L,
            shoulder_R_pitch=sh_R,
            shoulder_L_roll=4.0,
            shoulder_R_roll=4.0,
            elbow_L_bend=el_L,
            elbow_R_bend=el_R,
            hip_L_pitch=hip_L,
            hip_R_pitch=hip_R,
            knee_L_bend=knee_L,
            knee_R_bend=knee_R,
            ankle_L_pitch=ankle_L,
            ankle_R_pitch=ankle_R,
        )


def animate_idle(
    rig: Dict[str, object],
    start_frame: int,
    end_frame: int,
    *,
    fps: int = 24,
    head_look_deg: float = 12.0,
) -> None:
    """Subtle breathing & gentle head glance so character never freezes like a statue."""
    H: float = rig["height_m"]  # type: ignore[assignment]
    frames = list(range(start_frame, end_frame + 1, 6))
    if frames[-1] != end_frame:
        frames.append(end_frame)
    dur = max(1, end_frame - start_frame)
    for f in frames:
        u = (f - start_frame) / float(dur)
        t = (f - start_frame) / float(fps)
        breath = 0.005 * H * math.sin(2.0 * math.pi * 0.35 * t)
        look = head_look_deg * math.sin(math.pi * u)
        pose_character(
            rig,
            f,
            pelvis_z_offset=breath,
            head_yaw=look,
            shoulder_L_roll=5.0 + 1.5 * math.sin(2.0 * math.pi * 0.35 * t),
            shoulder_R_roll=5.0 + 1.5 * math.sin(2.0 * math.pi * 0.35 * t),
            elbow_L_bend=10.0,
            elbow_R_bend=10.0,
        )


def animate_wave(
    rig: Dict[str, object],
    start_frame: int,
    end_frame: int,
    *,
    fps: int = 24,
    hand: str = "R",
) -> None:
    """Raise one arm and wave smoothly, then lower slightly."""
    H: float = rig["height_m"]  # type: ignore[assignment]
    frames = list(range(start_frame, end_frame + 1, 4))
    if frames[-1] != end_frame:
        frames.append(end_frame)
    dur = max(1, end_frame - start_frame)
    use_right = hand.upper() != "L"
    for f in frames:
        u = (f - start_frame) / float(dur)
        t = (f - start_frame) / float(fps)
        # Smooth ramp up (0..0.25), hold & wave (0.25..0.85), ease down
        if u < 0.25:
            ramp = u / 0.25
        elif u > 0.85:
            ramp = max(0.0, (1.0 - u) / 0.15)
        else:
            ramp = 1.0
        wave = math.sin(2.0 * math.pi * 1.8 * t) * 18.0 * ramp
        kwargs = {
            "pelvis_z_offset": 0.004 * H * math.sin(2.0 * math.pi * 0.4 * t),
            "head_yaw": (-8.0 if use_right else 8.0) * ramp,
            "shoulder_L_roll": 5.0,
            "shoulder_R_roll": 5.0,
            "elbow_L_bend": 10.0,
            "elbow_R_bend": 10.0,
        }
        if use_right:
            kwargs["shoulder_R_pitch"] = 125.0 * ramp
            kwargs["shoulder_R_roll"] = 18.0 * ramp + wave * 0.5
            kwargs["elbow_R_bend"] = 35.0 * ramp + max(0.0, wave)
        else:
            kwargs["shoulder_L_pitch"] = 125.0 * ramp
            kwargs["shoulder_L_roll"] = 18.0 * ramp + wave * 0.5
            kwargs["elbow_L_bend"] = 35.0 * ramp + max(0.0, wave)
        pose_character(rig, f, **kwargs)


def animate_point(
    rig: Dict[str, object],
    start_frame: int,
    end_frame: int,
    *,
    hand: str = "R",
) -> None:
    """Raise one arm smoothly to point forward."""
    frames = [start_frame, int(start_frame + (end_frame - start_frame) * 0.35), end_frame]
    use_right = hand.upper() != "L"
    for idx, f in enumerate(frames):
        ramp = 0.0 if idx == 0 else 1.0
        kwargs = {
            "torso_pitch": 4.0 * ramp,
            "shoulder_L_roll": 4.0,
            "shoulder_R_roll": 4.0,
            "elbow_L_bend": 8.0,
            "elbow_R_bend": 8.0,
        }
        if use_right:
            kwargs["shoulder_R_pitch"] = 85.0 * ramp
            kwargs["elbow_R_bend"] = 6.0
        else:
            kwargs["shoulder_L_pitch"] = 85.0 * ramp
            kwargs["elbow_L_bend"] = 6.0
        pose_character(rig, f, **kwargs)


def animate_turn(
    rig: Dict[str, object],
    start_frame: int,
    end_frame: int,
    *,
    turn_deg: float = 90.0,
    start_facing_deg: Optional[float] = None,
) -> None:
    """Smooth in-place turn with slight natural head lead."""
    root: bpy.types.Object = rig["joints"]["root"]  # type: ignore[index]
    f0 = start_facing_deg if start_facing_deg is not None else math.degrees(root.rotation_euler[2])
    mid = (start_frame + end_frame) // 2
    pose_character(rig, start_frame, facing_deg=f0, head_yaw=0.0, elbow_L_bend=10.0, elbow_R_bend=10.0)
    pose_character(
        rig,
        mid,
        facing_deg=f0 + turn_deg * 0.45,
        head_yaw=max(-30.0, min(30.0, turn_deg * 0.25)),
        elbow_L_bend=14.0,
        elbow_R_bend=14.0,
    )
    pose_character(rig, end_frame, facing_deg=f0 + turn_deg, head_yaw=0.0, elbow_L_bend=10.0, elbow_R_bend=10.0)


def animate_sit(
    rig: Dict[str, object],
    start_frame: int,
    end_frame: int,
    *,
    seat_height_m: Optional[float] = None,
    head_look_deg: float = 10.0,
) -> None:
    """Seated pose on a chair/box of height `seat_height_m` with subtle head motion."""
    H: float = rig["height_m"]  # type: ignore[assignment]
    hip_z: float = rig["hip_z"]  # type: ignore[assignment]
    if seat_height_m is None:
        seat_height_m = 0.27 * H
    z_offset = seat_height_m - hip_z
    mid = (start_frame + end_frame) // 2
    for f, look in ((start_frame, -head_look_deg * 0.5), (mid, head_look_deg), (end_frame, 0.0)):
        pose_character(
            rig,
            f,
            pelvis_z_offset=z_offset,
            torso_pitch=3.0,
            head_yaw=look,
            hip_L_pitch=88.0,
            hip_R_pitch=88.0,
            knee_L_bend=88.0,
            knee_R_bend=88.0,
            shoulder_L_pitch=22.0,
            shoulder_R_pitch=22.0,
            elbow_L_bend=55.0,
            elbow_R_bend=55.0,
        )


# ---------------------------------------------------------------------------
# Simple white-model environment, props, lighting, and camera
# ---------------------------------------------------------------------------


def build_environment(
    style: str = "grid",
    bg_color: Union[str, Sequence[float]] = "#DCE1EA",
    floor_color: Union[str, Sequence[float]] = "#E6E9F0",
    grid_color: Union[str, Sequence[float]] = "#B4BDCB",
    podium_size: Tuple[float, float, float] = (2.2, 2.2, 0.25),
) -> None:
    """Build a clean studio/grid/podium pre-viz environment and neutral lighting."""
    scene = bpy.context.scene

    # World neutral background
    world = bpy.data.worlds.new("PrevizWorld")
    scene.world = world
    bg_rgba = parse_color(bg_color)
    world.color = bg_rgba[:3]
    if hasattr(world, "use_nodes"):
        world.use_nodes = True
    if world.node_tree is not None:
        bg_node = None
        for n in world.node_tree.nodes:
            if n.type == "BACKGROUND":
                bg_node = n
                break
        if bg_node is not None:
            bg_node.inputs["Color"].default_value = bg_rgba
            bg_node.inputs["Strength"].default_value = 0.50

    # Floor plane at Z = 0
    bpy.ops.mesh.primitive_plane_add(size=60.0, location=(0.0, 0.0, 0.0))
    floor = bpy.context.active_object
    floor.name = "PrevizFloor"

    if style == "grid":
        mat = bpy.data.materials.new("PrevizGridMat")
        mat.diffuse_color = parse_color(floor_color)
        if hasattr(mat, "use_nodes"):
            mat.use_nodes = True
        nt = mat.node_tree
        nt.nodes.clear()
        tex_coord = nt.nodes.new("ShaderNodeTexCoord")
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.offset = 0.0
        brick.inputs["Scale"].default_value = 1.0
        brick.inputs["Brick Width"].default_value = 1.0
        brick.inputs["Row Height"].default_value = 1.0
        brick.inputs["Mortar Size"].default_value = 0.025
        brick.inputs["Mortar Smooth"].default_value = 0.05
        brick.inputs["Color1"].default_value = parse_color(floor_color)
        brick.inputs["Color2"].default_value = parse_color(floor_color)
        brick.inputs["Mortar"].default_value = parse_color(grid_color)
        bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.inputs["Roughness"].default_value = 0.92
        if "Specular IOR Level" in bsdf.inputs:
            bsdf.inputs["Specular IOR Level"].default_value = 0.05
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        nt.links.new(tex_coord.outputs["Object"], brick.inputs["Vector"])
        nt.links.new(brick.outputs["Color"], bsdf.inputs["Base Color"])
        nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
        floor.data.materials.append(mat)
    else:
        floor.data.materials.append(make_matte_material("PrevizFloorMat", floor_color, roughness=0.92))

    if style == "podium":
        px, py, pz = podium_size
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.0, 0.0))
        pod = bpy.context.active_object
        pod.name = "PrevizPodium"
        pod.scale = (px, py, pz)
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        # Keep top surface of podium at Z = 0 so character feet stay grounded at Z = 0!
        pod.location = (0.0, 0.0, -pz / 2.0)
        pod.data.materials.append(make_matte_material("PodiumMat", "#F2F3F6", roughness=0.88))
        _set_flat_shading(pod)
        floor.location = (0.0, 0.0, -pz)

    # Clean neutral 3-point soft lighting (pure white, balanced so white models never clip)
    # 1. Key sun from front-top-left
    key_data = bpy.data.lights.new("KeyLight", type="SUN")
    key_data.energy = 1.65
    key_data.angle = math.radians(14.0)
    key_obj = bpy.data.objects.new("KeyLight", key_data)
    key_obj.rotation_euler = (math.radians(48), math.radians(-18), math.radians(-35))
    scene.collection.objects.link(key_obj)

    # 2. Soft fill area light from opposite side
    fill_data = bpy.data.lights.new("FillLight", type="AREA")
    fill_data.energy = 55.0
    fill_data.size = 6.0
    fill_obj = bpy.data.objects.new("FillLight", fill_data)
    fill_obj.location = (5.0, -4.0, 3.5)
    fill_obj.rotation_euler = (math.radians(65), 0.0, math.radians(50))
    scene.collection.objects.link(fill_obj)

    # 3. Subtle rim light to separate silhouettes cleanly
    rim_data = bpy.data.lights.new("RimLight", type="AREA")
    rim_data.energy = 45.0
    rim_data.size = 5.0
    rim_obj = bpy.data.objects.new("RimLight", rim_data)
    rim_obj.location = (-3.5, 5.5, 4.0)
    rim_obj.rotation_euler = (math.radians(-120), 0.0, math.radians(-30))
    scene.collection.objects.link(rim_obj)


def add_prop(
    kind: str,
    name: str,
    *,
    location: Tuple[float, float, float] = (0.0, 0.0, 0.0),
    rotation_z_deg: float = 0.0,
    size: Tuple[float, float, float] = (1.0, 1.0, 1.0),
    color: Union[str, Sequence[float]] = "#DDE1E8",
) -> bpy.types.Object:
    """Add a simple white-model geometric blocking prop grounded at `location`."""
    mat = make_matte_material(f"{name}_Mat", color, roughness=0.88)
    root = _add_empty(f"{name}_Root", location)
    root.rotation_euler = (0.0, 0.0, math.radians(rotation_z_deg))
    sx, sy, sz = size

    if kind == "box":
        _add_box(name, (sx, sy, sz), (0.0, 0.0, sz / 2.0), mat, parent=root)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=sx / 2.0, depth=sz, location=(0.0, 0.0, sz / 2.0))
        obj = bpy.context.active_object
        obj.name = name
        obj.parent = root
        obj.data.materials.append(mat)
        _set_flat_shading(obj)
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=sx / 2.0, location=(0.0, 0.0, sx / 2.0))
        obj = bpy.context.active_object
        obj.name = name
        obj.parent = root
        obj.data.materials.append(mat)
        _set_flat_shading(obj)
    elif kind == "table":
        top_t = min(0.08, sz * 0.12)
        leg_w = min(0.07, min(sx, sy) * 0.12)
        _add_box(f"{name}_Top", (sx, sy, top_t), (0.0, 0.0, sz - top_t / 2.0), mat, parent=root)
        for ix, lx in enumerate((-sx / 2.0 + leg_w, sx / 2.0 - leg_w)):
            for iy, ly in enumerate((-sy / 2.0 + leg_w, sy / 2.0 - leg_w)):
                _add_box(f"{name}_Leg_{ix}_{iy}", (leg_w, leg_w, sz - top_t), (lx, ly, (sz - top_t) / 2.0), mat, parent=root)
    elif kind == "chair":
        seat_h = sz * 0.52
        seat_t = 0.06
        leg_w = 0.045
        _add_box(f"{name}_Seat", (sx, sy, seat_t), (0.0, 0.0, seat_h - seat_t / 2.0), mat, parent=root)
        _add_box(f"{name}_Back", (sx, 0.06, sz - seat_h), (0.0, -sy / 2.0 + 0.03, seat_h + (sz - seat_h) / 2.0), mat, parent=root)
        for ix, lx in enumerate((-sx / 2.0 + leg_w, sx / 2.0 - leg_w)):
            for iy, ly in enumerate((-sy / 2.0 + leg_w, sy / 2.0 - leg_w)):
                _add_box(f"{name}_Leg_{ix}_{iy}", (leg_w, leg_w, seat_h - seat_t), (lx, ly, (seat_h - seat_t) / 2.0), mat, parent=root)
    elif kind == "doorway":
        # Wall of width sx, thickness sy, height sz with centered door opening (0.95m x 2.1m)
        door_w = min(0.95, sx * 0.4)
        door_h = min(2.10, sz * 0.78)
        side_w = (sx - door_w) / 2.0
        _add_box(f"{name}_LeftWall", (side_w, sy, sz), (-(door_w + side_w) / 2.0, 0.0, sz / 2.0), mat, parent=root)
        _add_box(f"{name}_RightWall", (side_w, sy, sz), ((door_w + side_w) / 2.0, 0.0, sz / 2.0), mat, parent=root)
        lintel_h = max(0.2, sz - door_h)
        _add_box(f"{name}_Lintel", (door_w, sy, lintel_h), (0.0, 0.0, door_h + lintel_h / 2.0), mat, parent=root)
    elif kind == "car":
        # Simplified low-poly car blockout (length along +Y = sy, width = sx, height = sz)
        body_h = sz * 0.45
        cabin_h = sz * 0.42
        wheel_r = sz * 0.24
        _add_box(f"{name}_Body", (sx, sy, body_h), (0.0, 0.0, wheel_r + body_h / 2.0), mat, parent=root)
        _add_box(f"{name}_Cabin", (sx * 0.86, sy * 0.50, cabin_h), (0.0, -sy * 0.05, wheel_r + body_h + cabin_h / 2.0), mat, parent=root)
        wheel_mat = make_matte_material(f"{name}_WheelMat", "#383D47", roughness=0.9)
        for ix, wx in enumerate((-sx / 2.0, sx / 2.0)):
            for iy, wy in enumerate((-sy * 0.30, sy * 0.30)):
                bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=wheel_r, depth=0.22, location=(wx, wy, wheel_r))
                wh = bpy.context.active_object
                wh.name = f"{name}_Wheel_{ix}_{iy}"
                wh.rotation_euler = (0.0, math.radians(90), 0.0)
                wh.parent = root
                wh.data.materials.append(wheel_mat)
                _set_flat_shading(wh)
    else:
        raise ValueError(f"Unknown prop kind: {kind!r}")
    return root


def setup_camera(
    start_pos: Tuple[float, float, float],
    start_target: Tuple[float, float, float],
    *,
    end_pos: Optional[Tuple[float, float, float]] = None,
    end_target: Optional[Tuple[float, float, float]] = None,
    lens_mm: float = 50.0,
    start_frame: int = 1,
    end_frame: int = 120,
    orbit_deg: float = 0.0,
) -> Tuple[bpy.types.Object, bpy.types.Object]:
    """Create a target-tracked camera with smooth start->end motion or orbit."""
    scene = bpy.context.scene
    cam_data = bpy.data.cameras.new("PrevizCamera")
    cam_data.lens = float(lens_mm)
    cam_data.clip_start = 0.05
    cam_data.clip_end = 500.0
    cam_obj = bpy.data.objects.new("PrevizCamera", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    target = _add_empty("PrevizCameraTarget", start_target)
    track = cam_obj.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"

    p0 = Vector(start_pos)
    t0 = Vector(start_target)
    p1 = Vector(end_pos) if end_pos is not None else p0.copy()
    t1 = Vector(end_target) if end_target is not None else t0.copy()

    if abs(orbit_deg) > 1e-3:
        # Smooth circular orbit around target while interpolating radius/height
        steps = 12
        rel0 = p0 - t0
        r0 = math.hypot(rel0.x, rel0.y)
        ang0 = math.atan2(rel0.y, rel0.x)
        rel1 = p1 - t1
        r1 = math.hypot(rel1.x, rel1.y) if end_pos is not None else r0
        for i in range(steps + 1):
            u = i / float(steps)
            f = int(round(start_frame + u * (end_frame - start_frame)))
            cur_t = t0.lerp(t1, u)
            ang = ang0 + math.radians(orbit_deg) * u
            r = r0 + (r1 - r0) * u
            z = p0.z + (p1.z - p0.z) * u
            cam_obj.location = (cur_t.x + r * math.cos(ang), cur_t.y + r * math.sin(ang), z)
            target.location = cur_t
            cam_obj.keyframe_insert(data_path="location", frame=f)
            target.keyframe_insert(data_path="location", frame=f)
    else:
        cam_obj.location = p0
        target.location = t0
        cam_obj.keyframe_insert(data_path="location", frame=start_frame)
        target.keyframe_insert(data_path="location", frame=start_frame)
        cam_obj.location = p1
        target.location = t1
        cam_obj.keyframe_insert(data_path="location", frame=end_frame)
        target.keyframe_insert(data_path="location", frame=end_frame)

    return cam_obj, target


# ---------------------------------------------------------------------------
# Version-safe Blender 3.x / 4.x / 5.x render configuration
# ---------------------------------------------------------------------------


ASPECT_RESOLUTIONS: Dict[str, Tuple[int, int]] = {
    "16:9": (1280, 720),
    "9:16": (720, 1280),
    "1:1": (768, 768),
    "4:3": (1024, 768),
    "3:4": (768, 1024),
    "21:9": (1344, 576),
}


def configure_render(
    *,
    aspect: str = "16:9",
    resolution: Optional[Tuple[int, int]] = None,
    fps: int = 24,
    duration_sec: float = 5.0,
    engine: str = "EEVEE",
    samples: int = 16,
) -> Tuple[int, int]:
    """Configure Blender render engine, resolution, and frame range safely across 3.x–5.x."""
    scene = bpy.context.scene
    w, h = resolution if resolution is not None else ASPECT_RESOLUTIONS.get(aspect, (1280, 720))
    # H.264 requires even dimensions
    w = int(w) - (int(w) % 2)
    h = int(h) - (int(h) % 2)

    scene.render.resolution_x = w
    scene.render.resolution_y = h
    scene.render.resolution_percentage = 100
    scene.render.fps = int(fps)
    scene.render.fps_base = 1.0

    start_frame = 1
    end_frame = max(2, int(round(duration_sec * fps)))
    scene.frame_start = start_frame
    scene.frame_end = end_frame

    # Clean standard color management (prevents washed-out / overly dark filmic shifts on white models)
    try:
        scene.view_settings.view_transform = "Standard"
    except Exception:
        pass

    # Pick available engine across Blender 3.6 / 4.2+ / 5.x
    # Note: CYCLES CPU works reliably inside GPU-restricted sandboxes & headless servers.
    eng_upper = engine.strip().upper()
    if eng_upper == "WORKBENCH":
        candidates = ["BLENDER_WORKBENCH", "CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"]
    elif eng_upper in ("CYCLES", "CPU", "AUTO"):
        candidates = ["CYCLES", "BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "BLENDER_WORKBENCH"]
    else:
        candidates = ["BLENDER_EEVEE", "BLENDER_EEVEE_NEXT", "CYCLES", "BLENDER_WORKBENCH"]

    for cand in candidates:
        try:
            scene.render.engine = cand
            break
        except Exception:
            continue

    if scene.render.engine == "CYCLES":
        scene.cycles.device = "CPU"
        scene.cycles.samples = int(samples)
        if hasattr(scene.cycles, "use_adaptive_sampling"):
            scene.cycles.use_adaptive_sampling = True
            scene.cycles.adaptive_threshold = 0.05
        if hasattr(scene.cycles, "use_denoising"):
            scene.cycles.use_denoising = True
        scene.cycles.max_bounces = 2
        scene.cycles.diffuse_bounces = 1
        scene.cycles.glossy_bounces = 0
        scene.cycles.transmission_bounces = 0
        scene.cycles.volume_bounces = 0
        scene.cycles.transparent_max_bounces = 2
    elif scene.render.engine in ("BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"):
        if hasattr(scene.eevee, "taa_render_samples"):
            scene.eevee.taa_render_samples = int(samples)
    elif scene.render.engine == "BLENDER_WORKBENCH":
        scene.display.shading.light = "STUDIO"
        scene.display.shading.color_type = "MATERIAL"
        scene.display.shading.show_shadows = True
        scene.display.shading.show_cavity = True

    return start_frame, end_frame


def render_preview_frames(
    preview_dir: str,
    frames: Sequence[int],
    prefix: str = "preview",
) -> List[str]:
    """Render selected keyframe PNGs for quick visual verification."""
    import os

    os.makedirs(preview_dir, exist_ok=True)
    scene = bpy.context.scene
    img = scene.render.image_settings
    if hasattr(img, "media_type"):
        img.media_type = "IMAGE"
    img.file_format = "PNG"
    if hasattr(img, "color_mode"):
        img.color_mode = "RGB"

    out_paths: List[str] = []
    for f in frames:
        scene.frame_set(int(f))
        out_path = os.path.join(preview_dir, f"{prefix}_f{int(f):04d}.png")
        scene.render.filepath = out_path
        bpy.ops.render.render(write_still=True)
        out_paths.append(out_path)
    return out_paths


def render_mp4(output_path: str) -> str:
    """Render full animation as H.264 MP4 ready for Seedance (即梦AI) upload."""
    import os

    out_abs = os.path.abspath(output_path)
    os.makedirs(os.path.dirname(out_abs), exist_ok=True)
    scene = bpy.context.scene
    img = scene.render.image_settings
    if hasattr(img, "media_type"):
        img.media_type = "VIDEO"
    img.file_format = "FFMPEG"
    scene.render.ffmpeg.format = "MPEG4"
    scene.render.ffmpeg.codec = "H264"
    scene.render.ffmpeg.constant_rate_factor = "MEDIUM"
    scene.render.ffmpeg.ffmpeg_preset = "GOOD"
    scene.render.ffmpeg.audio_codec = "NONE"
    scene.render.filepath = out_abs
    bpy.ops.render.render(animation=True)
    return out_abs
