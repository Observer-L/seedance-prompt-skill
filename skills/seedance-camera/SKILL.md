---
name: seedance-camera
description: >-
  Universal cinematography, camera movement, shot size, capture device optical
  profiles (专业相机虚化/普通手机跑焦/复古DV/运动相机), focal length, depth of field,
  and first-person POV camera skill for Seedance 2.0 and other AI video/image
  models. Use standalone or alongside seedance-prompt when the user asks to
  design camera movements (运镜设计), specify shot sizes/angles (景别与机位角度),
  write start-to-end camera paths (运镜起点到终点), specify camera vs smartphone
  optics/DOF/focus hunting (拍摄设备/景深虚化/手机跑焦/移焦), craft first-person POV,
  Selfie POV, handheld documentary shots (第一人称视角/手持纪实/自拍视角),
  emotion-driven shake or nodding/shaking head interactions (情绪微颤/点头摇头),
  or prevent visible cameras/phones.
---

# Seedance Camera & Optics Skill

专注于**运镜轨迹、景别机位与摄影光学参数**的独立可复用 Skill，既可**独立调用**完成镜头设计与运镜改写，也可被 `seedance-prompt` 或其他视频/分镜 Skill **协同调用**。

## 1. 识别摄影与运镜需求

先明确当前镜头的 3 个核心问题（信息不足时按题材给出最稳妥的默认值）：
- **画面主体与情绪**：人物情绪特写 / 产品细节展示 / 空间环境交代 / 动作跟拍？
- **镜头从哪走到哪（Endpoint）**：固定稳拍，还是从某景别/位置平稳过渡到另一落点？
- **光学与拍摄设备偏好**：专业电影机/微单浅景深虚化、普通手机偏深景深与自然微跑焦、复古 DV、运动相机，还是变形宽银幕？

## 2. 按需查阅摄影手册与协同 Skill

- 需要精准**景别、机位角度、运镜方式及「起点→终点」示范**时，读取 [shots-and-movements.md](./references/shots-and-movements.md)
- 需要**拍摄设备光学预设（专业相机/普通手机/DV/运动相机）、千禧年早期数字/胶片美学、焦段透视、景深/跑焦联动、移焦及防穿模法则**时，读取 [lens-and-optics.md](./references/lens-and-optics.md)
- 涉及**第一人称视角（POV）、模拟手持选项（手持摇晃/呼吸起伏/失衡抓拍/Motion Blur/Focus Drift）、Selfie 自拍视角、情绪微颤或点头/摇头交互**时，读取 [pov-and-handheld.md](./references/pov-and-handheld.md) 并按需参考 8 套模板 [pov-templates.md](./examples/pov-templates.md)
- **跨 Skill 协同**：
  - 需要专业布光、色温对比、动态光效，或 POV 出入明暗大光比环境下的自动曝光过渡与纪实无人工补光规范时，协同调用 `seedance-lighting`（[../seedance-lighting/SKILL.md](../seedance-lighting/SKILL.md)）
  - 需要匹配特定导演或影片的美学语法（如《关于莉莉周的一切》、王家卫、韦斯·安德森、维伦纽瓦等）时，协同调用 `seedance-director-style`（[../seedance-director-style/SKILL.md](../seedance-director-style/SKILL.md)）

## 3. 镜头语言构建五要素

构建可直接嵌入提示词的运镜与摄影描述时，按以下顺序组织：

`[景别与机位角度]` + `[主运镜（起点 → 终点）]` + `[焦段与景深/对焦行为]` + `[拍摄设备光学预设与画幅]` + `[运镜防崩坏约束]`

核心铁律：
1. **一镜一主运镜**：单镜头只组合 **1 个主景别/起点 + 1 个主运镜 + 1 个落点**，禁止“先推再拉再快速环绕”。
2. **明确速度修饰词**：在 Seedance 中必须加上 `缓慢（Slow）、平稳（Smooth）、克制` 等速度词，防止运动过快撕裂。
3. **写清「起点 → 终点」**：优先写 `从中景缓慢推镜至眼部特写`，让模型清楚镜头最终停在哪里。
4. **光学参数可视化**：不写玄学器材型号（如“某品牌相机参数表”），改写可见光学特征（如 `专业电影机 85mm 浅景深奶油虚化` 或 `普通手机偏深景深与极短暂自动对焦微跑焦回焦`）。
5. **设备 ↔ 景深 ↔ 对焦 ↔ 光影联动防冲突**：选定拍摄设备类型后，景深与布光必须匹配（如选“普通手机”就配偏深景深 + 短暂跑焦回焦 + 纪实无人工补光，禁止叠加奶油大虚化或商业棚拍面光）。

## 4. 硬性输出格式规范（必须结构化文本输出）

无论独立调用还是协同调用，**严禁输出一整段无换行散文或 JSON/YAML 等代码格式**（除非用户明确点名需要代码格式），必须严格按以下结构化标签文本输出：

- **被其他 Skill 协同调用时**：按以下结构化行格式直接返回，方便直接嵌入 `seedance-prompt` 的对应槽位：
  ```text
  【镜头】景别/机位角度 + 运镜起点→终点 + 焦段景深/设备光学质感 + 稳定/防穿帮描述
  【约束补充】如涉及手持/POV/手机跑焦/防设备穿帮，附对应镜头约束（否则可省）
  ```
- **独立被用户调用时**：统一按以下 3 块结构化格式输出：
  1. **可直接复制的结构化运镜提示词**（`text` 代码块包裹，强制按以下 4 标签逐行输出）：
     ```text
     【景别与机位】...
     【运镜路径】...（明确起点 → 终点与速度词）
     【光学与质感】...（拍摄设备预设、焦段、景深/对焦行为与画幅）
     【约束】...（防抖动、防失焦、防设备入画与防畸变底线）
     ```
  2. **参数拆解**（分点列出：拍摄设备预设、景别起点→终点、机位角度、焦段与景深/对焦行为、画幅建议）
  3. **备选镜头方案**（分点提供 1–2 个不同情绪或节奏的运镜替代方案）
