# Luyu Slow Conversation

《陈鲁豫·慢谈》EP 高赞评论长图 Codex Skill。

只需提供期数、嘉宾、完整播客标题和约 10 张 B 站评论截图，即可生成同款 1080 px 宽评论长图。Skill 会提取头像、昵称和评论正文，忽略点赞量等会变化的平台数据，并使用保留的原始 Logo 与模板资产进行确定性排版。

## 安装（二选一）

### 方法一：把 GitHub 地址发给 AI

直接把下面这句话发给 Codex 或其他支持安装 Codex Skill 的 AI：

```text
请安装这个 Codex Skill：
https://github.com/Sher-shi/luyu-slow-conversation/tree/main/artifact-template-ep
```

安装完成后，重启或刷新 Codex，通过 `$artifact-template-ep` 调用。

### 方法二：手动安装

下载或克隆本仓库，将 `artifact-template-ep` 文件夹复制到个人 Codex Skills 目录：

```text
~/.codex/skills/artifact-template-ep
```

重启或刷新 Codex 后，通过 `$artifact-template-ep` 调用。

## 使用

在提示词中提供：

- 期数，例如 `EP30`
- 嘉宾姓名；多位嘉宾用空格分开
- 完整播客标题
- 按展示顺序排列的 B 站评论截图

示例：

```text
使用 $artifact-template-ep 生成 EP30 评论长图。
嘉宾：小奇 林简七
标题：完整播客标题
评论截图见附件。
```

Skill 会生成输入清单、运行 `scripts/render_poster.py`、检查头像与会员角标，并输出 PNG 和验证报告。

## 目录

```text
artifact-template-ep/
├─ SKILL.md
├─ artifact-template.json
├─ agents/openai.yaml
├─ assets/
├─ references/
└─ scripts/render_poster.py
```

详细输入格式与质检规则分别位于：

- `artifact-template-ep/references/input-manifest.md`
- `artifact-template-ep/references/quality-check.md`

