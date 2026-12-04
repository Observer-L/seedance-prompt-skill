---
name: seedance-camera
description: >-
  Universal cinematography, camera movement, shot size, focal length, depth of
  field, and first-person POV camera skill for Seedance 2.0 and other AI
  video/image models. Use standalone or alongside seedance-prompt when the user
  asks to design camera movements (运镜设计), specify shot sizes/angles (景别与机位角度),
  write start-to-end camera paths (运镜起点到终点), choose focal lengths/DOF/rack
  focus (焦段/景深/移焦), craft first-person POV, Selfie POV, handheld documentary
  shots (第一人称视角/手持纪实/自拍视角), emotion-driven camera shake or nodding/shaking
  head interactions (情绪微颤/点头摇头), or prevent visible cameras/phones.
---

# Seedance Camera & Optics Skill

专注于**运镜轨迹、景别机位与摄影光学参数**的独立可复用 Skill，既可**独立调用**完成镜头设计与运镜改写，也可被 `seedance-prompt` 或其他视频/分镜 Skill **协同调用**。

## 1. 识别摄影与运镜需求

先明确当前镜头的 3 个核心问题（信息不足时按题材给出最稳妥的默认值）：
- **画面主体与情绪**：人物情绪特写 / 产品细节展示 / 空间环境交代 / 动作跟拍？
- **镜头从哪走到哪（Endpoint）**：固定稳拍，还是从某景别/位置平稳过渡到另一落点？
- **光学质感偏好**：商业锐利超清、35mm 电影胶片颗粒、2.39:1 变形宽银幕，还是纪实手持？

## 2. 按需查阅摄影手册与协同 Skill

- 需要精准**景别、机位角度、运镜方式及「起点→终点」示范**时，读取 [shots-and-movements.md](./references/shots-and-movements.md)
- 需要**焦段透视、景深、移焦（Rack Focus）、胶片/变形宽银幕参数与防穿模法则**时，读取 [lens-and-optics.md](./references/lens-and-optics.md)
- 涉及**第一人称视角（POV）、模拟手持选项（手持摇晃/呼吸起伏/失衡抓拍/Motion Blur/Focus Drift）、Selfie 自拍视角、情绪微颤或点头/摇头交互**时，读取 [pov-and-handheld.md](./references/pov-and-handheld.md) 并按需参考 7 套模板 [pov-templates.md](./examples/pov-templates.md)
- **跨 Skill 协同**：
  - 需要专业布光、色温对比、动态光效，或 POV 出入明暗大光比环境下的自动曝光过渡与纪实无人工补光规范时，协同调用 `seedance-lighting`（[../seedance-lighting/SKILL.md](../seedance-lighting/SKILL.md)）

## 3. 镜头语言构建五要素

构建可直接嵌入提示词的运镜与摄影描述时，按以下顺序组织：

`[景别与机位角度]` + `[主运镜（起点 → 终点）]` + `[焦段与景深/焦点变化]` + `[摄影机与画幅质感]` + `[运镜防崩坏约束]`

核心铁律：
1. **一镜一主运镜**：单镜头只组合 **1 个主景别/起点 + 1 个主运镜 + 1 个落点**，禁止“先推再拉再快速环绕”。
2. **明确速度修饰词**：在 Seedance 中必须加上 `缓慢（Slow）、平稳（Smooth）、克制` 等速度词，防止运动过快撕裂。
3. **写清「起点 → 终点」**：优先写 `从中景缓慢推镜至眼部特写`，让模型清楚镜头最终停在哪里。
4. **光学参数可视化**：不写玄学器材型号（如“某品牌相机参数表”），改写可见光学特征（如 `85mm 长焦浅景深虚化、2.39:1 变形宽银幕拉丝眩光、35mm 胶片颗粒`）。

## 4. 输出规范

- **被其他 Skill 协同调用时**：直接返回可直接填入 `【镜头】` 槽位的精炼结构化描述（含景别/机位、运镜起点→终点、光学质感及防抖动/防设备穿帮约束）。
- **独立被用户调用时**：严禁输出一大段长文，统一按以下结构化格式输出：
  1. **可直接复制的结构化运镜提示词**（代码块包裹，按 `【景别与机位】`、`【运镜路径】`、`【光学与质感】`、`【约束】` 分行）
  2. **参数拆解**（景别起点→终点、机位角度、焦段与景深、画幅建议）
  3. **备选镜头方案**（提供 1–2 个不同情绪或节奏的运镜替代方案）
