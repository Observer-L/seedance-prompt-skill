---
name: seedance-lighting
description: >-
  Universal lighting design, cinematography lighting setups, color mood,
  dynamic exposure transitions (动态曝光过渡/暗到明/明到暗), lens flare and optical
  glare (镜头眩光/逆光光斑), and documentary available-light rules (纪实禁人工灯光)
  for Seedance and other AI image/video models. Use standalone when the user
  asks to design lighting schemes (光影设计/布光方案), choose natural/studio/
  cinematic lighting, craft color atmosphere (色调情绪), or add dynamic lighting/
  exposure/lens-flare effects; or invoke alongside video/image prompt skills
  such as seedance-prompt.
---

# Seedance Lighting Design Library

全能通用光影设计 Skill，既可**独立调用**完成布光方案与光影词组设计，也可被 `seedance-prompt` 或其他文生图/文生视频 Skill **协同调用**。

## 1. 识别光影需求维度

接到光影设计或协同请求时，先明确以下 3 个核心维度（信息不足时按题材给出最佳默认组合）：
- **场景与主体**：室外自然 / 室内空间 / 商业棚拍 / 科幻奇幻；主体是人像、产品还是大场景。
- **光影基调**：写实自然 / 电影戏剧感 / 高级商业 / 风格化（赛博、日系通透、复古港风等）。
- **静态 vs 动态**：文生图/静态定帧重光位与质感；视频生成需额外控制**随时间变化的光影运动**且防频闪。

## 2. 按需查阅光影手册

根据目标风格按需读取对应参考文档（避免一次全量加载）：
- 自然时段光、天气光、窗影、体积光与环境实用光：[natural-and-ambient.md](./references/natural-and-ambient.md)
- 电影戏剧布光、人像经典光位、商业棚拍与产品材质反光：[cinematic-and-studio.md](./references/cinematic-and-studio.md)
- 风格化霓虹/奇幻/黑白电影光影、色彩情绪、动态曝光过渡、镜头眩光/光斑与纪实反人工打光规范：[stylized-and-dynamics.md](./references/stylized-and-dynamics.md)
- **跨 Skill 协同**：
  - 需要特定导演或影片的完整美学体系（如《关于莉莉周的一切》、岩井俊二、是枝裕和、王家卫、新海诚、韦斯·安德森、维伦纽瓦）时，协同调用 `seedance-director-style`（[../seedance-director-style/SKILL.md](../seedance-director-style/SKILL.md)）

## 3. 光影提示词构建五要素

构建可直接嵌入提示词的光影描述时，遵循五要素顺序：

`[主光源与光质]` + `[光位与方向]` + `[辅光/轮廓光与明暗比]` + `[色温与色调氛围]` + `[动态光效与稳定约束]`

编写原则：
1. **光质与方向具象化**：避免“光影很好看”，写清“柔和漫射自然窗光从左侧斜射入画”或“低角度黄金侧逆光勾勒发丝轮廓”。
2. **主辅有序不打架**：单镜头保持 **1 个主光源动机 + 1 个点缀轮廓光/环境反光**，不要堆砌过多矛盾光源。
3. **动态光影要缓而连贯**（视频专用）：如树影轻轻晃动、车灯平稳掠过面部、水面波光缓缓流转，以及镜头对准或扫过强光源时自然触发的眩光与光斑，避免高频率闪烁。
4. **守住画质底线**：结尾按需加 `光影过渡自然，高光不过曝，阴影保留层次，色彩稳定无频闪`。
5. **纪实风格严禁专业人工灯光**：在纪实、手持 POV、伪纪录片或生活写实风格中，仅依靠现场自然光或真实环境实用光（路灯/台灯/窗光），严禁无光源动机的棚拍面光、柔光箱或商业轮廓补光，允许真实的局部暗沉、轻微高光过曝与自动测光曝光过渡。

## 4. 硬性输出格式规范（必须结构化文本输出）

无论独立调用还是协同调用，**严禁输出一整段无换行散文或 JSON/YAML 等代码格式**（除非用户明确点名需要代码格式），必须严格按以下结构化标签文本输出：

- **被其他 Skill 协同调用时**：按以下结构化行格式直接返回，方便直接嵌入 `seedance-prompt` 的对应槽位：
  ```text
  【光影】主光源与光质 + 光位方向 + 辅光/色调氛围 + 动态光效/曝光过渡
  【约束补充】如涉及防频闪、反人工打光或眩光控制，附对应光影约束（否则可省）
  ```
- **独立被用户调用时**：统一按以下 3 块结构化格式输出：
  1. **可直接复制的结构化光影提示词**（`text` 代码块包裹，强制按以下 4 标签逐行输出）：
     ```text
     【主光与光位】...
     【辅光与色调】...
     【动态光效】...（无动态光效可写静态稳定受光）
     【约束】...（防频闪、高光不过曝、暗部层次及纪实反人工打光底线）
     ```
  2. **布光设计思路**（分点说明：主光 / 辅光 / 轮廓光 / 色温与曝光逻辑）
  3. **备选光影变体**（分点列出 1–2 个微调方向，如从暖调治愈改为高反差戏剧光）
