# Blender 白模预演场景范例库（可直接运行）

> 以下范例均可直接保存为 `scene.json` 并通过 `render_previz.py` 一键渲染出 `.mp4` 与三帧预览图；所有角色的颜色、身高均可随需求自由修改。

---

## 范例 1｜图 1 同款：红人台座/地面行走展示（自定义颜色与身高）

- **用途**：复刻参考图 1 的珊瑚红方块关节低模人偶（可改 `color: "white"` 或任意色值、`height_m` 任意身高），清晰展示迈步动态与正面朝向。

```json
{
  "render": {
    "aspect": "16:9",
    "resolution": [960, 540],
    "fps": 24,
    "duration_sec": 4.0,
    "engine": "CYCLES",
    "samples": 12
  },
  "environment": {
    "style": "podium",
    "podium_size": [3.2, 1.4, 0.28]
  },
  "characters": [
    {
      "name": "RedFigure",
      "height_m": 1.78,
      "color": "red",
      "accent_color": "#0F2458",
      "location": [-1.0, 0.0, 0.0],
      "facing_deg": -90,
      "motion": {
        "type": "walk",
        "step_hz": 1.65,
        "speed_mps": 0.65
      }
    }
  ],
  "camera": {
    "start_pos": [0.2, -4.0, 1.15],
    "start_target": [0.1, 0.0, 0.90],
    "end_pos": [0.6, -3.7, 1.15],
    "end_target": [0.5, 0.0, 0.90],
    "lens_mm": 50
  }
}
```

---

## 范例 2｜双人分色分身高交互预演（供即梦多角色 `@视频1` 防串人）

- **用途**：`1.82m` 蓝衣男主走向 `1.63m` 浅白女主，女主挥手打招呼；镜头平稳向前微推。上传即梦时，可用“蓝色人偶→`@图片1`、白色人偶→`@图片2`”精准绑定角色。

```json
{
  "render": {
    "aspect": "16:9",
    "resolution": [960, 540],
    "fps": 24,
    "duration_sec": 5.0,
    "engine": "CYCLES",
    "samples": 12
  },
  "environment": {
    "style": "grid"
  },
  "props": [
    {
      "kind": "doorway",
      "name": "BackWall",
      "location": [0.0, 3.2, 0.0],
      "size": [6.0, 0.25, 2.8],
      "color": "#DFE3EB"
    }
  ],
  "characters": [
    {
      "name": "ActorBlue",
      "height_m": 1.82,
      "color": "blue",
      "location": [-0.8, -1.2, 0.0],
      "facing_deg": -20,
      "motion": {
        "type": "walk",
        "start_frame": 1,
        "end_frame": 96,
        "step_hz": 1.55,
        "speed_mps": 0.75
      }
    },
    {
      "name": "ActorWhite",
      "height_m": 1.63,
      "color": "white",
      "location": [0.65, 1.6, 0.0],
      "facing_deg": 160,
      "motion": {
        "type": "wave",
        "hand": "R"
      }
    }
  ],
  "camera": {
    "start_pos": [2.8, -3.6, 1.6],
    "start_target": [0.0, 0.4, 0.95],
    "end_pos": [2.1, -2.2, 1.5],
    "end_target": [0.1, 1.0, 0.95],
    "lens_mm": 45
  }
}
```

---

## 范例 3｜竖屏 9:16 咖啡桌坐姿对谈 + 缓弧环绕运镜（带桌椅几何占位）

- **用途**：适合抖音/短剧竖屏机位预演，验证桌椅尺度、两人坐姿对视高度以及 40° 缓慢环绕运镜。

```json
{
  "render": {
    "aspect": "9:16",
    "resolution": [540, 960],
    "fps": 24,
    "duration_sec": 5.0,
    "engine": "CYCLES",
    "samples": 12
  },
  "environment": {
    "style": "grid"
  },
  "props": [
    {
      "kind": "table",
      "name": "CafeTable",
      "location": [0.0, 0.0, 0.0],
      "size": [1.0, 0.75, 0.74],
      "color": "#D7DCE5"
    },
    {
      "kind": "chair",
      "name": "ChairLeft",
      "location": [-0.72, 0.0, 0.0],
      "rotation_z_deg": -90,
      "size": [0.46, 0.46, 0.88],
      "color": "#CFD5DF"
    },
    {
      "kind": "chair",
      "name": "ChairRight",
      "location": [0.72, 0.0, 0.0],
      "rotation_z_deg": 90,
      "size": [0.46, 0.46, 0.88],
      "color": "#CFD5DF"
    }
  ],
  "characters": [
    {
      "name": "GuestA",
      "height_m": 1.76,
      "color": "white",
      "location": [-0.68, 0.0, 0.0],
      "facing_deg": -90,
      "motion": { "type": "sit", "seat_height_m": 0.46, "head_look_deg": 8 }
    },
    {
      "name": "GuestB",
      "height_m": 1.64,
      "color": "yellow",
      "location": [0.68, 0.0, 0.0],
      "facing_deg": 90,
      "motion": { "type": "sit", "seat_height_m": 0.46, "head_look_deg": -8 }
    }
  ],
  "camera": {
    "start_pos": [0.2, -3.1, 1.45],
    "start_target": [0.0, 0.0, 0.92],
    "end_pos": [0.2, -2.7, 1.40],
    "end_target": [0.0, 0.0, 0.92],
    "lens_mm": 50,
    "orbit_deg": 35
  }
}
```

---

## 范例 4｜进阶自定义 Python 脚本（精细手部/转身关键帧）

当 JSON 内置动作不够用（例如“先停步看表 → 突然转身指向门外”）时，直接写几行 Python 调用 `blocky_rig`：

```python
import os, sys
sys.path.insert(0, os.path.abspath("skills/seedance-white-model/scripts"))
import blocky_rig as br

br.reset_scene()
start_f, end_f = br.configure_render(aspect="16:9", resolution=(960, 540), fps=24, duration_sec=5.0, engine="CYCLES", samples=12)
br.build_environment(style="grid")
br.add_prop("car", "Sedan", location=(-1.8, 1.2, 0.0), rotation_z_deg=15, size=(1.85, 4.3, 1.45))

hero = br.create_blocky_character(name="Hero", height_m=1.80, color="red", location=(0.0, -0.5, 0.0), facing_deg=0)
# 1~48 帧向前走
br.animate_walk(hero, 1, 48, fps=24, speed_mps=0.85)
# 49~80 帧停步并向右转身 90 度
br.pose_character(hero, 60, facing_deg=-45, head_yaw=-20, hip_L_pitch=0, hip_R_pitch=0, knee_L_bend=4, knee_R_bend=4, shoulder_L_pitch=0, shoulder_R_pitch=15)
br.pose_character(hero, 85, facing_deg=-90, head_yaw=0, shoulder_R_pitch=85, elbow_R_bend=8)
# 85~120 帧保持指向姿态
br.pose_character(hero, 120, facing_deg=-90, head_yaw=0, shoulder_R_pitch=85, elbow_R_bend=8)

br.setup_camera(start_pos=(3.0, -3.4, 1.55), start_target=(0.0, 0.3, 0.95), end_pos=(2.2, -1.6, 1.5), end_target=(0.0, 1.2, 0.95), lens_mm=45, start_frame=start_f, end_frame=end_f)
br.render_preview_frames("./previews", [1, 60, 120])
br.render_mp4("./custom_previz.mp4")
```
