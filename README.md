# Seedance Prompt Skill

面向 **Seedance（即梦）** 视频生成模型的 Antigravity Skill，用于高效生成、优化与拆解高质量视频提示词（文生视频、图生视频、首尾帧、`@` 全能多模态参考及多镜头分镜脚本）。

## 目录结构

```text
seedance-prompt-skill/
├── .gitignore
├── plugin.json
├── README.md
└── skills/
    ├── seedance-prompt/
    │   ├── SKILL.md                        # 核心触发与工作流指令
    │   ├── references/                     # 按需加载的参考手册
    │   │   ├── omni-reference.md           # @图片/@视频/@音频 全能参考、编辑与续写指南
    │   │   ├── pitfalls.md                 # 防崩坏约束词、物理铁律与复盘表
    │   │   ├── storyboard-table.md         # 多人交互与多镜头空间站位连戏表
    │   │   └── onboarding.md               # 使用指南、3 套输入模板与 8 大实战案例（按需加载）
    │   ├── examples/                       # 按题材沉淀的高出片率范例
    │   │   ├── ecommerce.md                # 电商产品展示
    │   │   ├── narrative-short.md          # 叙事短片与多镜头分镜
    │   │   └── motion-transfer.md          # 运镜与动作复刻
    │   └── scripts/
    │       └── .gitkeep                    # 预留脚本目录（如分镜导出/API 对接）
    ├── seedance-camera/                    # 独立可复用的运镜、光学与 POV 摄影 Skill
    │   ├── SKILL.md                        # 镜头五要素公式与协同工作流
    │   ├── references/
    │   │   ├── shots-and-movements.md      # 景别、机位角度、运镜与起点→终点示范
    │   │   ├── lens-and-optics.md          # 拍摄设备预设、焦段透视、景深、移焦与防崩坏法则
    │   │   └── pov-and-handheld.md         # 第一人称 POV、手持纪实、自拍与情绪/交互速查
    │   └── examples/
    │       └── pov-templates.md            # 8 套 POV 实战模板（含手持纪实、自拍与防克隆）
    ├── seedance-lighting/                  # 独立可复用的全能通用光影 Skill
    │   ├── SKILL.md                        # 光影设计五要素与工作流
    │   └── references/
    │       ├── natural-and-ambient.md      # 自然光时段与环境实用光
    │       ├── cinematic-and-studio.md     # 电影人像布光与商业棚拍光
    │       └── stylized-and-dynamics.md    # 风格化光影、曝光过渡、镜头眩光与纪实反人工打光
    ├── seedance-director-style/            # 独立可复用的导演与电影美学 Skill
    │   ├── SKILL.md                        # 五维导演风格拆解与防串味规范
    │   └── references/
    │       └── director-styles.md          # 导演与电影美学风格库（莉莉周/岩井俊二/是枝裕和/王家卫/新海诚/韦斯·安德森/维伦纽瓦/大卫·芬奇）
    └── seedance-white-model/               # 独立可复用的 Blender 程序化白模预演视频 Skill
        ├── SKILL.md                        # Antigravity/Codex/Claude 驱动 Blender 图/文生白模 MP4 工作流
        ├── scripts/
        │   ├── blocky_rig.py               # 参数化方块关节低模人偶库（自定义颜色/身高/正面朝向标识/动作/场景）
        │   └── render_previz.py            # JSON 驱动一键无头渲染 CLI（输出 H.264 MP4 + 三帧预览 + .blend）
        ├── references/
        │   └── blender-previz-guide.md     # JSON Spec 字段、坐标系、参考图转坐标技巧与即梦 @视频1 对接写法
        └── examples/
            └── scene-specs.md              # 4 套可直接运行的白模场景 Spec 与自定义 Python 脚本范例
```

## 快速上手：用户输入范例

完整模板与 8 大「输入 → 结构化输出」实战案例见 [onboarding.md](./skills/seedance-prompt/references/onboarding.md)。

### 1. 标准 6 行输入模板（可直接复制填空）

```text
任务：<新视频（T2V/I2V/R2V） / 首尾帧（FLF2V） / 原片之后续写 / 局部修改（Edit） / 只诊断不重写>
画幅与时长：<例如 16:9，8 秒>
素材：<例如 @图片1 锁定完整人物外观，不继承背景；@视频1 只参考运镜>
风格/设备：<例如 《关于莉莉周的一切》风格 / 专业电影机 / 普通智能手机 POV>
故事与声音：<开始状态 → 主要动作变化 → 结束状态；环境声/台词要求>
输出：<完整方案 / 只要最终提示词 / 只诊断不重写>
```

### 2. 五类高频自然语言触发示范

- **模糊口语直接出稿**：`帮我写一个 16:9、8 秒的雨夜街边跑车提示词，画面要高级一点、有质感、人物有落地感别像 P 上去浮着。只要最终提示词。`
- **指定导演风格（多 Skill 协同）**：`用 @图片1 的白衬衫少年，按《关于莉莉周的一切》风格生成 16:9 盛夏稻田视频，戴老式有线耳机迎风站立，只要蝉鸣风声和一点钢琴声。`
- **Blender 程序化生成即梦白模视频**：`根据这张参考图用 Blender 生成一个 16:9、5 秒的简单白模预演视频：1.80m 红色方块人偶向前走两步，1.63m 白色人偶在右前方招手，镜头缓慢推进，渲染出 MP4 方便我传到即梦当 @视频1。`
- **POV 互动防克隆**：`@图片1 是咖啡馆对面坐着的女生，拍第一人称普通手机 POV：我端咖啡放到她面前，注意前景手穿深色袖口别克隆出第二个她，纯窗光不要棚拍光。`
- **旧提示词只诊断不重写**：`别改写我的故事，只诊断下面提示词哪里有冲突：“普通手机拍，85mm 奶油虚化；固定机位 360 度环绕主角边跑边不小心滑倒。”`

## 本地挂载到 Antigravity

建议通过 `~/.gemini/config/skills.json` 注册，无需复制文件，修改仓库后在新会话直接生效：

```json
{
  "entries": [
    {
      "path": "~/AIGC/seedance-prompt-skill/skills"
    }
  ]
}
```

或者使用软链接方式挂载：

```bash
mkdir -p ~/.gemini/config/skills
ln -s ~/AIGC/seedance-prompt-skill/skills/seedance-prompt ~/.gemini/config/skills/seedance-prompt
```

## 初始化 Git 并推送到 GitHub

```bash
cd ~/AIGC/seedance-prompt-skill
git init
git add .
git commit -m "feat: init seedance-prompt skill"
```

使用 GitHub CLI 创建并推送（公开仓库可用 `--public`，私有仓库改用 `--private`）：

```bash
gh repo create seedance-prompt-skill --private --source=. --remote=origin --push
```

或在 GitHub 网页端新建空仓库后执行：

```bash
git branch -M main
git remote add origin https://github.com/<你的用户名>/seedance-prompt-skill.git
git push -u origin main
```

## 日常版本管理与迭代建议

- `feat:` 新增题材模板或适配 Seedance 新特性
- `fix:` 根据“废片”向 `references/pitfalls.md` 补充防崩坏约束或修正触发描述
- `docs:` 补充高出片率案例或完善使用说明
- 稳定节点使用 `git tag -a v1.0.0 -m "..."` 打标签，便于对比与回滚
