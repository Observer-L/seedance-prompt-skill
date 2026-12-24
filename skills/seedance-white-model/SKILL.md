---
name: seedance-white-model
description: >-
  Programmatically generate simple 3D blocky white-model / color-coded
  mannequin pre-viz videos (MP4) using headless Blender Python (bpy) for
  ByteDance Seedance 2.0 (即梦AI) @视频1 motion, blocking, and camera transfer.
  Designed for coding agents (Antigravity, Codex, Claude Code) to turn a
  reference image or text description into an articulated low-poly blocky
  mannequin video with customizable height, color, orientation visor/chest
  markers, simple geometric props, and smooth camera paths. Use when the user
  asks to create a Blender white-model/pre-viz video (Blender白模视频/方块人偶预演/
  用Blender生成白模/参考图或文字生成即梦白模视频/制作@视频1动作运镜参考视频).
---

# Seedance Blender White-Model Pre-Viz Generator（Blender 程序化白模视频生成）

由 **Antigravity / Codex / Claude Code** 直接驱动 **本地 Blender（无头 Python 渲染）**，把用户的**参考图片**或**文字/分镜描述**快速生成干净、可控、物理准确的 **3D 方块关节低模预演视频（H.264 MP4）**，直接上传至 **即梦 AI（Seedance 2.0）** 作为 **`@视频1`**（运镜/走位/动作复刻母版）。

> **核心定位**：不是让即梦靠文字猜白模，而是由 Coding Agent 在本地用 Blender 精准建出**带正面朝向标识的方块关节人偶**（支持任意自定义**身高**与**颜色**，多人可分色防串人）+ 极简几何占位场景 + 精准关键帧动作与运镜，渲染出即梦可直接消费的标准 `.mp4`，并按需附带配套的即梦 `R2V` 提示词。

## 1. 标准人偶造型与参数约定

内置可复用建模与动画库 [scripts/blocky_rig.py](./scripts/blocky_rig.py) 复刻标准方块关节低模人偶结构：
- **低模多面体球头 + 正面贴面深色眼带**：平直着色（Flat Shading）12×8 低模球头，正面眼部多边形直接着色为高对比深色眼带，确保正/侧/背朝向在即梦参考中 100% 不混淆。
- **方块躯干 + 正面胸腹朝向条**：矩形体块躯干配正面深色横条，即使转头也能精准识别身体正面朝向。
- **全关节分节四肢 + L 形方靴**：肩/肘/腕/髋/膝/踝均带独立枢轴与深色关节缝；双脚为 L 形靴体（带前伸脚尖）且默认稳落地面 `Z = 0`。
- **可自定义身高与颜色**：
  - `height_m`：单位米（默认 `1.75`，如 `1.62` / `1.85` / `1.20`），全身关节与体块严格按身高比例归一化，脚底始终精准贴地 `Z = 0`。
  - `color`：单人默认哑光白模 `white`，也支持任意颜色预设（`red`、`blue`、`yellow`、`green`、`orange`、`purple`、`cyan`、`pink`、`grey`、`clay` 等）或任意 `#RRGGBB` 十六进制色值。
- **硬性铁律——多人同框严禁同色（防即梦分身/串人）**：
  - 只要场景中出现 **≥ 2 名人物模型**，**严禁任意两名人物使用相同颜色或极相近色系**（如多人都是白色/灰白色、或同为近似红色），以免即梦 AI 将 `@视频1` 中的多个人物误识别为**同一个人的多个分身**。
  - 必须按高对比度逐一分配独立纯色（推荐顺序：`red`、`blue`、`yellow`、`green`、`purple`、`orange`、`cyan`、`pink`、`white`、`charcoal`）；内置脚本 `render_previz.py` 亦已内置强制色差护栏 `ensure_distinct_character_colors()`，检测到重复或过近颜色会自动改派并提示；编写自定义 Python 脚本时同样必须严格遵守该铁律。
- **坐标系约定**：`+Y` 为人物正面朝向，`+X` 为人物右侧，`+Z` 朝上，地面 `Z = 0`。

## 2. 端到端执行工作流（5 步闭环）

接到用户“用参考图片或文字生成白模视频”的请求时，严格按以下 5 步执行：

### 步骤 1：解析输入 → 拆解场景规格（Scene Spec）
- **若用户提供参考图片**：
  1. 提取画幅比例（`16:9` / `9:16` / `1:1`）、机位高度与焦段感（广角 `24–35mm` / 标准 `50mm` / 中长焦 `85mm`）。
  2. 统计主体数量，估算各自站位 `(x, y, 0)`、朝向角度 `facing_deg`、大致身高 `height_m` 与动作意图；若未指定颜色，单人默认 `white`（或参考图主色，如 `red`），**多人场景必须强制为每名人物分配互不相同的高对比纯色（绝不重色）**。
  3. 仅提取支撑构图与交互的**极简几何占位体**（桌子 `table`、椅子 `chair`、墙与门洞 `doorway`、台座 `podium`、箱体 `box`、简模汽车 `car` 等），剥离一切非必要装饰。
- **若用户提供文字或分镜**：
  1. 确定时长（默认 `5s` @ `24fps`，即梦常用 `5s–8s`）、画幅与单镜头核心变化（遵守一镜一主动作 + 一镜一平滑运镜）。
  2. 信息不足时按合理默认值补齐（身高 `1.75m`、网格地面 `grid`、中性柔和三点光），仅在画幅或动作方向存在严重歧义时追问最多 1–2 个问题。

### 步骤 2：探测本地 Blender 与兼容配置
按顺序查找 Blender 可执行文件：
- macOS：`/Applications/Blender.app/Contents/MacOS/Blender` 或 `which blender`
- Linux：`which blender`
- Windows：`blender.exe` 或 `C:\Program Files\Blender Foundation\Blender *\blender.exe`

**跨沙盒与 Blender 3.x / 4.x / 5.x 铁律**：
- **必加环境变量与启动参数**：在 Antigravity / Codex / Claude Code 等沙盒环境中运行 Blender 时，务必使用：
  ```bash
  BLENDER_USER_RESOURCES=/tmp/blender_user <BLENDER_BIN> --background --factory-startup --python ...
  ```
  防止 Blender 读取受限的用户配置目录报错。
- **渲染引擎选择**：
  - 在无 GPU / macOS 沙盒拦截 Metal 环境下，**默认使用 `CYCLES` 纯 CPU 快渲**（脚本已自动配置 `device='CPU'`, `samples=12`, `max_bounces=2`, `use_denoising=True`，960×540 单帧仅约 1.5–2 秒，稳定零崩溃）。
  - 若处于非沙盒且有 Metal/OpenGL 显卡环境，可切换 `"engine": "EEVEE"`（脚本自动兼容 3.x/5.x 的 `BLENDER_EEVEE` 与 4.2–4.5 的 `BLENDER_EEVEE_NEXT`）或 `"WORKBENCH"` 以秒级出片。

### 步骤 3：生成场景配置或定制 Python 脚本
- **标准场景（推荐，零样板代码）**：将场景写为简洁的 JSON Spec 文件，直接调用内置一键渲染器 [scripts/render_previz.py](./scripts/render_previz.py)（完整字段见 [references/blender-previz-guide.md](./references/blender-previz-guide.md) 与 [examples/scene-specs.md](./examples/scene-specs.md)）。
- **复杂自定义动作/多道具交互**：新建短小的 Python 脚本，`sys.path.insert(0, ".../scripts")` 后直接 `import blocky_rig as br`，组合 `create_blocky_character()`、`pose_character()`、`animate_walk()`、`add_prop()`、`setup_camera()` 与 `render_mp4()`。

### 步骤 4：无头渲染 + 视觉自检（必做）
1. 先输出 `--preview-dir` 首/中/尾 3 张校验帧与 `.mp4`（或大时长时先 `--previews-only` 快速出 3 张图验收构图后再出完整 `.mp4`）：
   ```bash
   BLENDER_USER_RESOURCES=/tmp/blender_user <BLENDER_BIN> \
     --background --factory-startup \
     --python <SKILL_DIR>/scripts/render_previz.py -- \
     --spec scene.json \
     --output previz.mp4 \
     --preview-dir ./previews \
     --save-blend previz.blend
   ```
2. **校验清单**（通过查看首/中/尾帧确认）：
   - 角色脚底是否稳落地面 `Z = 0`、无悬空或穿地？
   - 头顶与主体是否完整在画幅内、无裁切出框？
   - 正面眼带与胸条朝向是否与用户描述的朝向/对视关系一致？
   - **多人场景下，是否每名人物都拥有肉眼清晰可区分的不同颜色（绝对无同色/近色撞车）？**
   - 镜头移动是否平滑克制、无穿墙遮挡？
   发现构图或姿态问题时，微调 JSON 坐标/角度后重渲，直到无误再交付。

### 步骤 5：交付成果与可选即梦配套提示词
向用户交付：
1. **成品路径**：生成的 `.mp4` 白模视频路径、可二次微调的 `.json` / `.py` 脚本路径及 `.blend` 工程路径（如已保存）。
2. **关键参数摘要**：画幅、分辨率、帧率时长、角色身高与颜色映射表（例如 `红色人偶 = 1.80m 主角甲`、`白色人偶 = 1.62m 主角乙`）。
3. **可选即梦 AI（Seedance 2.0）配套 `R2V` 提示词**（若用户准备直接喂给即梦使用）：协同调用 `seedance-prompt`（[../seedance-prompt/SKILL.md](../seedance-prompt/SKILL.md)），严格按标准结构化标签格式输出——在首行 `【参考映射】` 一次性绑定 `@视频1 = 白模预演参考`（写明**禁止迁移方块低模外观、颜色、眼带与网格地面**，仅复用走位、动作节奏与运镜轨迹）及各 `@图片` 角色名，后文一律直接用素材名指代，绝不重复写 `@素材`！

## 3. 按需查阅参考文档与协同 Skill

- **JSON Spec 完整字段、Python `blocky_rig` API、坐标与旋转符号规范、参考图转坐标指南**：[references/blender-previz-guide.md](./references/blender-previz-guide.md)
- **4 套可直接运行的场景 Spec / 脚本范例 + 配套即梦 `R2V` 提示词**：[examples/scene-specs.md](./examples/scene-specs.md)
- **跨 Skill 协同**：
  - 需要把渲染好的白模 `.mp4` 写成即梦 `@视频1` 完整 `R2V / V2V` 成片提示词时，协同调用 `seedance-prompt`（[../seedance-prompt/SKILL.md](../seedance-prompt/SKILL.md)）
  - 需要专业运镜起点→终点设计或焦段透视参考时，协同调用 `seedance-camera`（[../seedance-camera/SKILL.md](../seedance-camera/SKILL.md)）
