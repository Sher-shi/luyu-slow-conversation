---
name: artifact-template-guest-teaser
description: "Create an image using the 陈鲁豫·慢谈 Guest Teaser 海报 template and its retained reference file. Use when the user selects this template, names 陈鲁豫·慢谈 Guest Teaser 海报, or explicitly invokes $artifact-template-guest-teaser. 根据嘉宾截图与关键词，制作保留原始 Logo 的《陈鲁豫·慢谈》暗金剪影嘉宾预告海报。"
---

# 陈鲁豫·慢谈 Guest Teaser 海报

根据一张嘉宾截图和标题/关键词，制作《陈鲁豫·慢谈》暗金剪影嘉宾预告海报。参考成品为 `assets/reference.png`；可直接使用的幕布背景为 `assets/clean-background.png`。

## 收集输入

默认只需要：

1. 1 张嘉宾照片或截图（清晰的半身或全身照均可）。
2. 预告文案：一个标题，或 1–3 条关键词；保留用户提供的原始中文用字与标点。
3. 若用户未指定，默认将最后一条关键词作为金色强调；若只有一个标题，则不额外强调。

缺少照片或文案时，询问用户补充。不得为了凑版式编造人物身份、经历、奖项或播出信息。

## 固定视觉与版式

- 画布：竖版 1086×1448 px。
- 背景：深棕色天鹅绒幕布、克制的琥珀暖光，中部略亮、上下与两侧压暗。
- 人物：嘉宾压成近黑色剪影，优先上半身构图；保留可辨识的发型、眼镜、姿态轮廓。发丝可有细微透光，衣物内部不表现褶皱；仅允许局部、柔和、非连续的逆光。
- 文字：置于人物的黑色主体区域，米白色宋体风格，分隔线为低饱和暗金。可按文案长度调字号与行距，但保持留白、居中和安静的访谈气质。
- 禁止生成或重绘任何品牌标识、节目名、B站图形、二维码、水印或额外文案。

## Logo：绝对不可改动

`assets/logo-lockup.png` 是用户提供的 B站与节目 Logo 原始文件，具有最高优先级：

- 不得重绘、裁切、缩放、滤镜、调色、描边、压缩重采样或让图像模型处理它。
- 先生成/编辑不含 Logo 与文字的背景和人物底图；随后将 `logo-lockup.png` 以原始像素、未缩放方式直接合成至画布 `(0, -112)`。
- 成品必须在透明 Logo 覆盖区域内逐像素核验，与 `assets/logo-lockup.png` 对应像素完全一致；若不一致，停止交付并重新合成。

## 工作流

1. 读取 `artifact-template.json`，并检查 `assets/reference.png`、`assets/clean-background.png` 与 `assets/logo-lockup.png`。
2. 将嘉宾照片用作身份与姿态参考，用 $imagegen 生成或编辑无文字、无 Logo 的人物剪影底图。使用 `assets/reference.png` 作为光影与构图参考；人物应在中心且有足够黑色区域承载文案。
3. 使用 `assets/clean-background.png` 或同等的无文字幕布背景，与人物剪影合成。不要把文字交给图像模型生成。
4. 使用系统字体/图形合成工具添加用户给出的标题或关键词；必要时按最后一条关键词突出显示的默认规则进行金色强调。
5. 最后直接、未缩放覆盖 `assets/logo-lockup.png`。视觉检查文字可读性、人物边缘是否自然、没有多余文字或水印，并进行 Logo 像素核验。
6. 输出 PNG 并预览；默认不覆盖旧版本，使用版本化文件名。

## 交付检查

- 人物、背景和文字符合用户输入；无虚构信息。
- 标题/关键词没有错字、乱码或缺字。
- Logo 像素校验为 0 处不匹配。
- 图中无除用户文案以外的文字、模型水印或擅自添加的 Logo。
