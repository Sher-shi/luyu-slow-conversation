# 输入清单

渲染器读取 UTF-8 JSON。所有截图路径相对于清单文件所在目录解析，也可使用绝对路径。

## 字段

- `episode`：`EP29` 或 `29`，渲染时统一为 `EP29`。
- `guest`：嘉宾显示名；多位嘉宾用普通空格分开，例如 `小奇 林简七`。
- `title`：底部完整播客标题，不含栏目名、期数和“视频播客”等平台后缀。
- `comments`：按展示顺序排列的评论数组。
- `source_file`：原截图文件。
- `nickname`：昵称原文。
- `text`：评论正文。用 `\n` 表示明确的段落换行；不要写入点赞量、日期或回复数。
- `avatar.frame_box`：包含需要保留的头像装饰框/角标的 `[左, 上, 右, 下]` 像素框。
- `avatar.core_box`：头像主体的像素框，用于缩放到 96 px。
- `avatar.badge_center`：会员角标在原截图中的中心点；仅装饰框头像需要靠角标定位时填写。
- `avatar.badge_anchor`：角标在 160 px 头像容器中的目标点，通常为 `[112, 112]`。
- `avatar.preserve_circle`：只有头像需强制圆形裁切时设为 `true`。

坐标采用 Pillow 规则：右、下边界不包含在裁切范围内。

## 示例

```json
{
  "episode": "EP29",
  "guest": "蔡琴",
  "title": "不要抱歉，不要告别，我们的一生已经满溢",
  "comments": [
    {
      "source_file": "comment-01.png",
      "nickname": "贡菜粥",
      "text": "开头“海上好黑”已经让人泪目了……",
      "avatar": {
        "frame_box": [13, 11, 54, 52],
        "core_box": [14, 12, 54, 52]
      }
    },
    {
      "source_file": "comment-02.png",
      "nickname": "示例会员",
      "text": "示例正文。",
      "avatar": {
        "frame_box": [26, 10, 70, 54],
        "core_box": [29, 12, 69, 52],
        "badge_center": [58.5, 43.5],
        "badge_anchor": [112, 112]
      }
    }
  ]
}
```

## 头像坐标校准

1. 放大原截图，先框出完整头像或装饰框作为 `frame_box`。
2. 再框出不含角标和外框的头像主体作为 `core_box`。普通圆形头像通常约 40×40 px。
3. 普通会员头像仍用 `core_box` 居中，角标随 `frame_box` 保留。
4. 装饰框头像若按主体居中会偏移，则填写 `badge_center` 和 `[112,112]` 的 `badge_anchor`。
5. 非圆形人物头像可以使用实际人物可见区域作为 `core_box`，避免把透明/白边计入 96 px。

