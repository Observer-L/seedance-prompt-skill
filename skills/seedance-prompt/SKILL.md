---
name: seedance-prompt
description: >-
  Generate, refine, and break down video generation prompts tailored for
  ByteDance Seedance (即梦). Use when the user asks to write or optimize
  Seedance video prompts, text-to-video (文生视频), image-to-video (图生视频),
  first/last-frame transitions (首尾帧), first-person POV (第一人称视角),
  multi-modal @-reference prompts (@图片/@视频/@音频), or multi-shot video
  storyboards (多镜头分镜脚本).
---

# Seedance Video Prompt Generator

## 1. 识别模式与补齐关键信息

先判断用户请求属于以下哪种场景：
- **文生视频（T2V）**：纯文字构思全新画面与动作
- **图生视频 / 首尾帧（I2V）**：已有静态主体图或首尾帧，重点描述动态变化、运镜与过渡
- **全能参考（Omni-Reference）**：使用 `@图片1`、`@视频1`、`@音频1` 调度角色、服装、运镜或音画同步
- **多镜头分镜脚本**：复杂剧情或长广告，需拆分为多个 5–10 秒独立镜头

若需求过于宽泛，只提出 **1–3 个最关键的问题**（如画幅比例、是否有参考素材、风格偏好）。若用户明确要求“直接出稿”或场景已清晰，则合理补齐默认值并在输出中注明假设。

## 2. 按需查阅参考资料与示例

根据当前任务类型按需读取对应文档（避免一次全量加载）：
- 需要精准景别、运镜或光影风格词时，读取 [camera-and-lighting.md](./references/camera-and-lighting.md)
- 涉及 `@图片` / `@视频` / `@音频`、首尾帧或音画卡点时，读取 [omni-reference.md](./references/omni-reference.md)
- 检查常见废片雷区或补充稳定约束词时，读取 [pitfalls.md](./references/pitfalls.md)
- 按题材参考成品结构：
  - 电商产品展示：[ecommerce.md](./examples/ecommerce.md)
  - 叙事短片与多镜头分镜：[narrative-short.md](./examples/narrative-short.md)
  - 运镜与动作复刻：[motion-transfer.md](./examples/motion-transfer.md)
- 需要深度光影设计、专业布光、色调情绪或动态光效时，协同调用 `seedance-lighting` Skill（[../seedance-lighting/SKILL.md](../seedance-lighting/SKILL.md)）
- 涉及第一人称视角（POV）、手持纪实跟拍、自拍视角（Selfie POV）或心理状态/点头摇头镜头交互时，协同调用 `seedance-pov` Skill（[../seedance-pov/SKILL.md](../seedance-pov/SKILL.md)）

## 3. 提示词构建公式

单镜头默认采用导演级六要素结构：

`[主体与具体外貌]` + `[慢而连贯的动作]` + `[场景与环境时间]` + `[景别与运镜]` + `[风格光影与声音氛围]` + `[稳定性约束]`

编写核心原则：
1. **具象替代抽象**：不用“很美、顶级大片、炫酷”，改用可渲染的视觉描述（如 `35mm 胶片颗粒、黄昏侧逆光、浅景深`）。
2. **控制单镜动作密度**：动作偏慢、柔、连贯；避免高速奔跑、剧烈肢体交织或复杂多人交互；复杂剧情拆为多镜头。
3. **多模态职责明确**：有参考素材时写清 `@图片1` 锁定什么、`@视频1` 复刻什么、`@音频1` 匹配什么，避免相互冲突。
4. **图生视频不抢戏**：I2V 场景不重复堆砌原图已固定的静物细节，聚焦“如何动”和“镜头怎么走”。
5. **收尾加稳定约束**：在末尾附上防止畸变、闪烁、漂移的简洁约束词。

## 4. 交付前自检

对照 [pitfalls.md](./references/pitfalls.md) 快速检查：
- 单镜头是否在 5–10 秒内塞入过多场景切换或复杂动作？
- 图生视频或 `@图片` 参考是否与原图设定发生描述冲突？
- 是否存在容易触发平台审核拦截的敏感或高风险表述？

## 5. 输出格式

按以下结构输出，方便用户直接复制使用：
1. **可直接复制的 Seedance Prompt**（放在代码块中；默认输出中文，若用户要求英文或双语则补充英文对照）
2. **建议参数与素材映射**（推荐画幅比例、单镜时长、生成模式，以及 `@图片1/@视频1/@音频1` 对应说明）
3. **备选微调方向**（提供 1–2 个更换运镜、光影或节奏的改写思路）
