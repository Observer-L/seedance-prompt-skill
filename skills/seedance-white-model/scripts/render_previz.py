"""JSON-driven headless Blender renderer for Seedance white-model pre-viz videos.

Usage:
    BLENDER_USER_RESOURCES=/tmp/blender_user \
      /Applications/Blender.app/Contents/MacOS/Blender \
      --background --factory-startup \
      --python skills/seedance-white-model/scripts/render_previz.py -- \
      --spec scene.json --output out.mp4 [--preview-dir ./previews] [--save-blend out.blend]
"""

from __future__ import annotations

import argparse
import json
import os
import sys

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import bpy  # noqa: E402
import blocky_rig as br  # noqa: E402


def parse_args() -> argparse.Namespace:
    argv = sys.argv
    if "--" in argv:
        argv = argv[argv.index("--") + 1 :]
    else:
        argv = []
    parser = argparse.ArgumentParser(description="Render blocky pre-viz MP4 from a JSON scene spec.")
    parser.add_argument("--spec", required=True, help="Path to JSON scene spec file.")
    parser.add_argument("--output", required=True, help="Output .mp4 file path.")
    parser.add_argument("--preview-dir", default=None, help="Optional dir to save start/mid/end PNG previews.")
    parser.add_argument("--save-blend", default=None, help="Optional path to save the generated .blend file.")
    parser.add_argument("--previews-only", action="store_true", help="Only render PNG previews without full MP4.")
    return parser.parse_args(argv)


def build_from_spec(spec: dict) -> tuple[int, int]:
    br.reset_scene()

    render_cfg = spec.get("render", {})
    fps = int(render_cfg.get("fps", 24))
    duration_sec = float(render_cfg.get("duration_sec", 5.0))
    aspect = str(render_cfg.get("aspect", "16:9"))
    resolution = tuple(render_cfg["resolution"]) if "resolution" in render_cfg else None
    engine = str(render_cfg.get("engine", "CYCLES"))
    samples = int(render_cfg.get("samples", 12))

    start_frame, end_frame = br.configure_render(
        aspect=aspect,
        resolution=resolution,
        fps=fps,
        duration_sec=duration_sec,
        engine=engine,
        samples=samples,
    )

    env_cfg = spec.get("environment", {})
    br.build_environment(
        style=str(env_cfg.get("style", "grid")),
        bg_color=env_cfg.get("bg_color", "#DCE1EA"),
        floor_color=env_cfg.get("floor_color", "#E6E9F0"),
        grid_color=env_cfg.get("grid_color", "#B4BDCB"),
        podium_size=tuple(env_cfg.get("podium_size", (2.2, 2.2, 0.25))),
    )

    for idx, prop in enumerate(spec.get("props", [])):
        br.add_prop(
            kind=str(prop.get("kind", "box")),
            name=str(prop.get("name", f"Prop_{idx+1}")),
            location=tuple(prop.get("location", (0.0, 0.0, 0.0))),
            rotation_z_deg=float(prop.get("rotation_z_deg", 0.0)),
            size=tuple(prop.get("size", (1.0, 1.0, 1.0))),
            color=prop.get("color", "#DDE1E8"),
        )

    characters = [dict(ch) for ch in spec.get("characters", [])]
    # Hard guardrail: multi-character scenes must never share the same/near-identical color
    reassigned = br.ensure_distinct_character_colors(characters)
    for actor_name, old_c, new_c in reassigned:
        print(
            f"COLOR_GUARDRAIL: reassigned {actor_name} from {old_c!r} to {new_c!r} "
            "(multi-character scenes require distinct colors to avoid Seedance clone confusion)"
        )

    rigs = {}
    for idx, ch in enumerate(characters):
        name = str(ch.get("name", f"Actor_{idx+1}"))
        rig = br.create_blocky_character(
            name=name,
            height_m=float(ch.get("height_m", 1.75)),
            color=ch.get("color", "white"),
            accent_color=ch.get("accent_color"),
            joint_color=ch.get("joint_color", "#1B1E26"),
            location=tuple(ch.get("location", (0.0, 0.0, 0.0))),
            facing_deg=float(ch.get("facing_deg", 0.0)),
        )
        rigs[name] = rig

        # Apply preset motion if specified
        motion = ch.get("motion")
        if isinstance(motion, str):
            motion = {"type": motion}
        if isinstance(motion, dict):
            mtype = str(motion.get("type", "idle")).lower()
            m_start = int(motion.get("start_frame", start_frame))
            m_end = int(motion.get("end_frame", end_frame))
            if mtype == "walk":
                br.animate_walk(
                    rig,
                    m_start,
                    m_end,
                    fps=fps,
                    speed_mps=motion.get("speed_mps"),
                    step_hz=float(motion.get("step_hz", 1.65)),
                    stride_deg=float(motion.get("stride_deg", 28.0)),
                    arm_swing_deg=float(motion.get("arm_swing_deg", 24.0)),
                    in_place=bool(motion.get("in_place", False)),
                )
            elif mtype == "run":
                br.animate_walk(
                    rig,
                    m_start,
                    m_end,
                    fps=fps,
                    speed_mps=motion.get("speed_mps", 2.4),
                    step_hz=float(motion.get("step_hz", 2.4)),
                    stride_deg=float(motion.get("stride_deg", 40.0)),
                    arm_swing_deg=float(motion.get("arm_swing_deg", 42.0)),
                    in_place=bool(motion.get("in_place", False)),
                )
            elif mtype == "idle":
                br.animate_idle(
                    rig,
                    m_start,
                    m_end,
                    fps=fps,
                    head_look_deg=float(motion.get("head_look_deg", 12.0)),
                )
            elif mtype == "wave":
                br.animate_wave(
                    rig,
                    m_start,
                    m_end,
                    fps=fps,
                    hand=str(motion.get("hand", "R")),
                )
            elif mtype == "point":
                br.animate_point(
                    rig,
                    m_start,
                    m_end,
                    hand=str(motion.get("hand", "R")),
                )
            elif mtype == "turn":
                br.animate_turn(
                    rig,
                    m_start,
                    m_end,
                    turn_deg=float(motion.get("turn_deg", 90.0)),
                )
            elif mtype == "sit":
                br.animate_sit(
                    rig,
                    m_start,
                    m_end,
                    seat_height_m=motion.get("seat_height_m"),
                    head_look_deg=float(motion.get("head_look_deg", 10.0)),
                )

        # Optional custom pose keyframes (can override or supplement presets)
        for kf in ch.get("keyframes", []):
            kf_copy = dict(kf)
            frame = int(kf_copy.pop("frame"))
            if "root_loc" in kf_copy:
                kf_copy["root_loc"] = tuple(kf_copy["root_loc"])
            br.pose_character(rig, frame, **kf_copy)

    cam_cfg = spec.get("camera", {})
    br.setup_camera(
        start_pos=tuple(cam_cfg.get("start_pos", (3.2, -3.6, 1.55))),
        start_target=tuple(cam_cfg.get("start_target", (0.0, 0.5, 0.95))),
        end_pos=tuple(cam_cfg["end_pos"]) if "end_pos" in cam_cfg else None,
        end_target=tuple(cam_cfg["end_target"]) if "end_target" in cam_cfg else None,
        lens_mm=float(cam_cfg.get("lens_mm", 50.0)),
        start_frame=start_frame,
        end_frame=end_frame,
        orbit_deg=float(cam_cfg.get("orbit_deg", 0.0)),
    )

    return start_frame, end_frame


def main() -> None:
    args = parse_args()
    with open(args.spec, "r", encoding="utf-8") as fh:
        spec = json.load(fh)

    start_frame, end_frame = build_from_spec(spec)

    if args.save_blend:
        blend_abs = os.path.abspath(args.save_blend)
        os.makedirs(os.path.dirname(blend_abs), exist_ok=True)
        bpy.ops.wm.save_as_mainfile(filepath=blend_abs)
        print("SAVED_BLEND:", blend_abs)

    if args.preview_dir:
        mid_frame = (start_frame + end_frame) // 2
        paths = br.render_preview_frames(args.preview_dir, [start_frame, mid_frame, end_frame])
        for p in paths:
            print("PREVIEW_PNG:", p)

    if not args.previews_only:
        mp4_path = br.render_mp4(args.output)
        print("RENDERED_MP4:", mp4_path)


if __name__ == "__main__":
    main()
