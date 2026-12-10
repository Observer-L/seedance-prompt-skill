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
    │   │   └── onboarding.md               # 使用引导、最小输入模板与学习示例（按需加载）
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
    └── seedance-director-style/            # 独立可复用的导演与电影美学 Skill
        ├── SKILL.md                        # 五维导演风格拆解与防串味规范
        └── references/
            ├── east-asian-auteurs.md       # 东亚导演美学（莉莉周/岩井俊二/是枝裕和/王家卫/新海诚）
            └── western-cinema-auteurs.md   # 欧美导演美学（韦斯·安德森/维伦纽瓦/大卫·芬奇）
```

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
