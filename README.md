# Luyu Slow Conversation Skills

《陈鲁豫·慢谈》内容制作的 Codex Skill 集合。每个 Skill 都是独立可安装、可调用的模板；它们共享“Logo 必须使用原始文件直接合成”的要求，但用途不同。

## Skill 一览

| Skill | 用途 | 需要提供的内容 | 调用方式 |
| --- | --- | --- | --- |
| [`artifact-template-ep`](skills/artifact-template-ep/) | 制作 EP 高赞评论长图 | 期数、嘉宾、完整播客标题、约 10 张 B 站评论截图 | `$artifact-template-ep` |
| [`artifact-template-guest-teaser`](skills/artifact-template-guest-teaser/) | 制作嘉宾预告剪影海报 | 嘉宾照片/截图，以及标题或 1–3 条关键词 | `$artifact-template-guest-teaser` |

### EP 高赞评论长图

生成 1080 px 宽的评论长图。Skill 会提取头像、昵称和评论正文，忽略会持续变化的点赞数据，并按保留的节目视觉模板排版。

```text
使用 $artifact-template-ep 生成 EP30 评论长图。
嘉宾：小奇 林简七
标题：完整播客标题
评论截图见附件。
```

### 嘉宾预告剪影海报

生成 1086×1448 px 的竖版暗金剪影海报。嘉宾照片会被处理为上半身黑色剪影，关键词排在人物暗部；默认将最后一条关键词作金色强调。Logo 只会从模板内保留的原始文件直接覆盖合成。

```text
使用 $artifact-template-guest-teaser 制作嘉宾预告海报。
嘉宾照片见附件。
关键词：
「初代选秀」
「告别成名标签」
「从喜剧走向大荧幕」
```

## 安装

可只安装需要的单个 Skill，也可以下载整个仓库后分别安装。

### 方式一：把 Skill 地址发给 Codex

复制下方任一段文字发送给 Codex 或其他支持 Codex Skill 的 AI：

```text
请安装这个 Codex Skill：
https://github.com/Sher-shi/luyu-slow-conversation/tree/main/skills/artifact-template-ep
```

```text
请安装这个 Codex Skill：
https://github.com/Sher-shi/luyu-slow-conversation/tree/main/skills/artifact-template-guest-teaser
```

安装完成后，刷新或重启 Codex，再通过对应的 `$artifact-template-*` 名称调用。

### 方式二：手动安装

下载或克隆本仓库，将所需 Skill 文件夹复制到个人 Codex Skills 目录：

```text
~/.codex/skills/
├─ artifact-template-ep/
└─ artifact-template-guest-teaser/
```

## 仓库结构

```text
skills/
├─ artifact-template-ep/              # EP 高赞评论长图
│  ├─ SKILL.md                         # 使用说明与工作流
│  ├─ assets/                          # 原始 Logo、背景、预览与参考图
│  ├─ references/                      # 输入清单与质检规范
│  └─ scripts/                         # 确定性排版脚本
└─ artifact-template-guest-teaser/     # 嘉宾预告剪影海报
   ├─ SKILL.md                         # 使用说明、Logo 保护与质检规则
   ├─ assets/                          # 原始 Logo、幕布背景、预览与参考图
   └─ agents/                          # Codex 模板元数据
```

新增模板时，请直接在 `skills/` 下新增一个以 `artifact-template-` 开头的文件夹，并包含 `SKILL.md`、`artifact-template.json`、`agents/openai.yaml` 与所需资产。
