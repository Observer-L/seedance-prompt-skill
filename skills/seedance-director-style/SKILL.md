---
name: seedance-director-style
description: >-
  Universal director style and cinema aesthetics skill for Seedance 2.0 and
  other AI video/image models. Translates auteur and film visual signatures
  into executable medium texture, framing/camera grammar, lighting/color recipe,
  pacing/soundscape, and anti-cliché constraints. Use standalone or alongside
  seedance-prompt, seedance-camera, and seedance-lighting when the user asks
  for a director or film aesthetic (导演风格/电影美学/关于莉莉周的一切/岩井俊二/
  是枝裕和/王家卫/新海诚/韦斯·安德森/维伦纽瓦/大卫·芬奇黑色悬疑).
---

# Seedance Director Style & Cinema Aesthetics

把“像某位导演 / 某部电影的风格”翻译成 Seedance 2.0 可直接执行的**五维物理施工语言**。

> **核心原则**：**绝不只写空泛的导演名字或电影片名**（模型容易误解成字幕、海报或拼贴鬼畜），必须拆解为**拍摄媒介质感 + 构图运镜语法 + 光影色彩配方 + 表演与声景节奏 + 防串味禁忌**五块物理描述。

## 1. 风格选型与防冲突铁律

1. **一镜一主风格**：单镜头最多锁定 **1 位主导演风格**，严禁将互斥美学硬拼（例如把是枝裕和的克制生活自然光与王家卫的迷离霓虹慢门抽帧混在一起）。
2. **媒介 ↔ 光影自动对齐**：选定导演或影片美学后，拍摄媒介与光影边界必须同步锁定（如《关于莉莉周的一切》必须配早期数字高清微溢光与纯现场自然光，严禁配 8K 商业棚拍光或暖粉糖水滤镜）。
3. **未收录导演即时拆解**：若用户点名本库尚未收录的导演或影片，直接按第 3 节「五维公式」拆解其代表性的摄影媒介、构图、色温光比与声景节奏再交付。

## 2. 按需查阅风格手册与跨 Skill 协同

按区域与题材按需加载对应手册（不要一次全量读取）：
- **东亚导演与电影美学**（《关于莉莉周的一切》、岩井俊二青春逆光风、是枝裕和、王家卫、新海诚）：[east-asian-auteurs.md](./references/east-asian-auteurs.md)
- **欧美导演与类型片美学**（韦斯·安德森对称童话、丹尼斯·维伦纽瓦巨物史诗、大卫·芬奇现代黑色悬疑）：[western-cinema-auteurs.md](./references/western-cinema-auteurs.md)
- **跨 Skill 协同**：
  - 生成完整分镜剧本、多模态 `@` 参考或检查物理铁律时，协同调用 `seedance-prompt`（[../seedance-prompt/SKILL.md](../seedance-prompt/SKILL.md)）
  - 需要把风格中的焦段、设备光学或手持微颤细化为运镜起点→终点时，协同调用 `seedance-camera`（[../seedance-camera/SKILL.md](../seedance-camera/SKILL.md)）
  - 需要展开动态曝光过渡、镜头眩光或环境光位细节时，协同调用 `seedance-lighting`（[../seedance-lighting/SKILL.md](../seedance-lighting/SKILL.md)）

## 3. 导演风格构建五要素

`[拍摄媒介与胶片/数字质感]` + `[标志性构图与运镜语法]` + `[核心光影与色彩配方]` + `[表演节奏与环境声景]` + `[防串味与防崩坏禁忌]`

- **分清相近流派**：例如同为岩井俊二，**《情书》/《四月物语》**偏 35mm 柔美暖白治愈逆光，**《关于莉莉周的一切》**则是千禧年早期高清数字、高明度翡翠绿 + 清冷青蓝与刺眼过曝盛夏孤寂感，切忌混为一谈。
- **保留克制，不做全片糊片**：面对王家卫慢快门拖影或莉莉周式早期数码过曝时，必须写清“五官清晰可辨、动作可追踪、无高频乱闪”，防止模型生成不可控废片。

## 4. 硬性输出格式规范（必须结构化文本输出）

无论独立调用还是协同调用，**严禁输出一整段无换行散文或 JSON/YAML 等代码格式**（除非用户明确点名需要代码格式），必须严格按以下结构化标签文本输出：

- **被其他 Skill 协同调用时**：按以下结构化行格式直接返回，方便拆入总导演七要素对应槽位：
  ```text
  【风格基调】目标导演/电影美学定位 + 拍摄媒介质感
  【镜头建议】标志性构图、景别起点→终点与手持/稳定器质感
  【光影建议】主光动机、核心色板与光学炫光/泛白特征
  【声音与节奏】表演停顿留白与标志性环境声景
  【防串味约束】禁用的冲突滤镜、灯光与画质禁忌
  ```
- **独立被用户调用时**：统一按以下 3 块结构化格式输出：
  1. **可直接复制的结构化导演风格提示词**（`text` 代码块包裹，强制按以下 5 标签逐行输出）：
     ```text
     【风格与媒介】...
     【构图与运镜】...
     【光影与色彩】...
     【节奏与声景】...
     【防串味约束】...
     ```
  2. **风格视觉拆解**（分点说明：核心识别特征、与相近风格的区分边界）
  3. **备选变体方向**（分点提供 1–2 个同导演/同流派下的时段或情绪变体，如日戏稻田转夜戏荧光灯走廊）
