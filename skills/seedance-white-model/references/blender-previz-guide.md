# Blender 白模预演参考手册（JSON Spec、Python API 与即梦对接）

> 面向 Antigravity / Codex / Claude Code 的程序化 Blender 预演速查手册。内置脚本位于 `../scripts/blocky_rig.py` 与 `../scripts/render_previz.py`。

---

## 一、坐标系与人体朝向约定（严防反方向与反关节）

- **世界坐标**：`+Y` 为角色默认正面朝向，`+X` 为角色右侧，`+Z` 竖直向上，地面在 `Z = 0.0`。
- **`facing_deg`（绕 Z 轴朝向角）**：
  - `0`：面朝 `+Y`（远离默认 `-Y` 侧相机，向右前/远景走）
  - `90`：面朝 `-X`（向左）
  - `-90`：面朝 `+X`（向右）
  - `180`：面朝 `-Y`（正对 `-Y` 侧相机）
- **`pose_character()` 直观角度符号（已封装镜像，写左右手不会写反）**：
  - `torso_pitch`：`+` 前倾，`-` 后仰；`torso_yaw`：`+` 左转，`-` 右转
  - `head_pitch`：`+` 低头，`-` 抬头；`head_yaw`：`+` 左看，`-` 右看
  - `shoulder_L_pitch` / `shoulder_R_pitch`：`+` 手臂前摆，`+90` 平举向前，`+130` 高举挥手；`-` 后摆
  - `shoulder_L_roll` / `shoulder_R_roll`：`+` 手臂向身体外侧抬起（左右已自动镜像）
  - `elbow_L_bend` / `elbow_R_bend`：`+` 手肘自然向前弯曲（`0` 伸直，`90` 直角）
  - `hip_L_pitch` / `hip_R_pitch`：`+` 抬腿向前迈步，`-` 向后蹬腿
  - `knee_L_bend` / `knee_R_bend`：`+` 膝盖自然向后弯曲（`0` 伸直，`90` 坐姿）
  - `ankle_L_pitch` / `ankle_R_pitch`：`+` 勾脚尖，`-` 绷脚背

---

## 二、JSON Scene Spec 完整字段速查（供 `render_previz.py` 使用）

```json
{
  "render": {
    "aspect": "16:9",          // 支持 "16:9"(1280x720) / "9:16"(720x1280) / "1:1"(768x768) / "4:3" / "3:4" / "21:9"
    "resolution": [960, 540],  // 可选：显式覆盖宽高（快速 CPU 预演推荐 960x540 或 540x960；成片可用 1280x720）
    "fps": 24,                 // 帧率，默认 24
    "duration_sec": 5.0,       // 时长（秒），默认 5.0
    "engine": "CYCLES",        // "CYCLES"(沙盒/无GPU最稳，自动CPU+降噪) | "EEVEE"(有GPU最快) | "WORKBENCH"
    "samples": 12              // 采样数：CYCLES CPU 预演 8~16 即可干净快速
  },
  "environment": {
    "style": "grid",           // "grid"(1米方格地面，运镜和步速最直观) | "studio"(纯灰白地面) | "podium"(图1同款白台座)
    "bg_color": "#DCE1EA",     // 可选背景色
    "floor_color": "#E6E9F0",  // 可选地面色
    "grid_color": "#B4BDCB",   // 可选网格线色
    "podium_size": [2.2, 2.2, 0.25] // 仅 style="podium" 生效，台面顶面自动对齐 Z=0
  },
  "props": [
    {
      "kind": "box",           // "box" | "cylinder" | "sphere" | "table" | "chair" | "doorway" | "car"
      "name": "Desk",
      "location": [0.0, 1.5, 0.0],
      "rotation_z_deg": 0,
      "size": [1.4, 0.7, 0.75],
      "color": "#DCE0E8"
    }
  ],
  "characters": [
    {
      "name": "ActorA",
      "height_m": 1.80,        // 身高（米），脚底到头顶精确等于 height_m
      "color": "red",          // 预设名: white/clay/grey/red/blue/cobalt/yellow/green/orange/purple/pink/cyan/charcoal 或 "#RRGGBB"
      "accent_color": "#0F2458", // 可选：正面眼带与胸条颜色（不填自动根据身体颜色选高对比色）
      "location": [0.0, 0.0, 0.0],
      "facing_deg": 0,
      "motion": {
        "type": "walk",        // "walk" | "run" | "idle" | "wave" | "point" | "turn" | "sit"
        "start_frame": 1,
        "end_frame": 120,
        "step_hz": 1.65,       // walk/run 专用：步频
        "speed_mps": 1.2,      // walk/run 专用：省略时按身高自动匹配防滑步速度
        "in_place": false,     // true 时原地踏步（如台座展示）
        "hand": "R",           // wave/point 专用："L" 或 "R"
        "turn_deg": 90,        // turn 专用：正值左转，负值右转
        "seat_height_m": 0.45  // sit 专用：坐垫高度
      },
      "keyframes": [           // 可选：叠加或完全自定义任意帧姿态
        { "frame": 1, "head_yaw": 0, "shoulder_R_pitch": 0 },
        { "frame": 60, "head_yaw": -20, "shoulder_R_pitch": 90, "elbow_R_bend": 20 }
      ]
    }
  ],
  "camera": {
    "start_pos": [3.0, -3.5, 1.6],
    "start_target": [0.0, 0.5, 0.95],
    "end_pos": [2.2, -2.2, 1.5],     // 省略时为固定机位
    "end_target": [0.0, 1.0, 0.95],  // 省略时锁定 start_target
    "lens_mm": 45,
    "orbit_deg": 0                   // 非 0 时绕 target 做平滑圆弧环绕（度）
  }
}
```

---

## 三、从参考图片反推 Blender 场景的实用技巧

当用户发来一张参考图（照片、分镜草图或概念图），要求做成简单白模视频时，按以下经验值快速估算坐标：
1. **构图与机位距离**：
   - **全身中全景（含脚与头顶留白）**：`50mm` 镜头距主体约 `3.8–4.8m`；`35mm` 约 `2.8–3.5m`；相机高度 `Z ≈ 0.55–0.85 * H`（约 `1.0–1.5m`）。
   - **半身中景**：`50mm` 距主体约 `2.0–2.5m`，`target.z ≈ 0.72 * H`（胸口到颈部高度）。
   - **低角度仰拍**：相机 `Z ≈ 0.35–0.60m`，`target.z ≈ 0.65 * H`。
   - **高角度微俯拍**：相机 `Z ≈ 2.2–3.2m`，`target.z ≈ 0.50 * H`。
2. **身高参考默认值**：
   - 成年男性默认 `1.78–1.82m`；成年女性默认 `1.63–1.68m`；青少年 `1.55–1.70m`；儿童 `1.10–1.30m`；如用户指定具体身高（如 `1.72m`、`1.90m`），严格按指定值写入 `height_m`。
3. **颜色分配铁律（多人严禁同色，防即梦识别为同一人分身）**：
   - **单人纯白模预演**：默认 `color: "white"`（或按用户要求指定 `red` / `grey` 等）。
   - **双人及多人预演（硬性禁止同色/近色）**：**绝对不能让两名及以上人物模型使用相同或相近颜色**（例如两个白人或两个灰人），否则即梦 AI 极易把 `@视频1` 中的多人误判为“同一个人的多个分身”。必须按高对比度分配互不相同的纯色（内置推荐序列：`red` → `blue` → `yellow` → `green` → `purple` → `orange` → `cyan` → `pink` → `white` → `charcoal`），在即梦 `R2V` 提示词里直接按颜色精准映射身份（例如：`@视频1 中的红色人偶动作与走位映射到 @图片1 男主，蓝色人偶映射到 @图片2 女主`）。
   - **内置程序护栏**：`render_previz.py` 在建人前会自动调用 `br.ensure_distinct_character_colors()` 校验所有人物的 sRGB 色差距离；一旦发现重复或过于接近的颜色，会自动改派下一个高对比度未用色并在终端输出 `COLOR_GUARDRAIL` 提示。自定义 Python 脚本可直接调用 `br.pick_distinct_color(used_colors)` 或 `br.ensure_distinct_character_colors(char_list)`。

---

## 四、沙盒运行与渲染加速建议

1. **所有沙盒环境通用命令模板**：
   ```bash
   BLENDER_USER_RESOURCES=/tmp/blender_user \
     /Applications/Blender.app/Contents/MacOS/Blender \
     --background --factory-startup \
     --python skills/seedance-white-model/scripts/render_previz.py -- \
     --spec scene.json \
     --output previz.mp4 \
     --preview-dir ./previews
   ```
2. **速度与清晰度平衡**：
   - **沙盒 / 无 GPU 环境（`CYCLES` CPU）**：建议先用 `960x540`（横屏）或 `540x960`（竖屏）、`samples: 8~12`、`fps: 24` 渲染，对即梦 `@视频1` 动作/运镜提取已经极其清晰，5 秒成片（120 帧）仅需约 1–2 分钟；校验构图时可先加 `--previews-only` 在 5 秒内出首/中/尾 3 张图验收。
   - **本机非沙盒有 GPU 环境（`EEVEE`）**：设为 `"engine": "EEVEE"` + `1280x720`，5 秒 120 帧通常 10 秒内即可完成。

---

## 五、将 Blender 白模 `.mp4` 接入即梦 AI（Seedance 2.0）配套写法

把渲染出的 `.mp4` 上传至即梦作为 `@视频1`，搭配真实人物/场景参考图 `@图片1` 使用 **R2V（全能参考）** 时，务必在首行 `【参考映射】` 一次性指定好素材名与**禁止迁移方块人偶材质与颜色**的边界，后文一律直接用素材名指代（不再重复写 `@图片1`/`@视频1`）：

```text
【参考映射】@图片1 = 真实主角（锁定完整外貌、发型与穿搭，不继承原图背景）；@视频1 = 白模预演参考（红色方块人偶对应真实主角，仅复刻走位路径、转身朝向、肢体动作节奏与相机运镜轨迹，严禁迁移方块低模造型、红色色块、深色眼带与网格地面）
【主体】真实主角立于场景之中，写实自然
【动作】真实主角严格复刻白模预演参考中红色人偶的走位路径、步伐速度、停步节奏与抬手手势变化，动作自然真实流畅
【场景】<替换为真实目标场景，如：雨后黄昏的城市街角咖啡馆外>
【镜头】完全复刻白模预演参考的机位高度、焦段透视与缓慢推进运镜轨迹
【光影】<替换为真实目标光影，如：柔和黄昏自然侧逆光>
【声音】<替换为真实目标声景>
【约束】彻底消除白模预演参考中的三维白模方块质感、深色眼带条纹与网格参考线，画面呈真实电影实拍质感，真实主角五官与手指结构自然，无闪烁无重影
```
