# wechat-channels-video-publisher

微信视频号创作者后台（`channels.weixin.qq.com`）自动上传与草稿发布 Agent Skill。

可作为 [wechat-channels-video-maker](https://github.com/ajaxhe/wechat-channels-video-maker) 短视频生产流水线的 **P5 收尾子技能**衔接运行，也可对任意已渲染好的视频单集目录（含 `out/video.mp4`、`out/cover.png`、`post.md`）独立调用。

## 核心特性

- **登录态自动检测与原标签页续传**：自动检测 `https://channels.weixin.qq.com/platform/post/create` 登录状态；未登录时保持登录页开启并引导用户微信快捷登录/扫码，登录完成后自动重暂存文件并在同一标签页无缝续传。
- **浏览器沙盒上传预检与暂存（`scripts/stage_draft_uploads.py`）**：自动解析 `post.md` 校验视频号短标题 `≤ 16` 字硬性限制，并将 9:16 成片与 3:4 封面暂存至内置浏览器专属上传沙盒 `browser_sandbox/uploads/`。
- **`<wujie-app>` 微前端穿透与全字段自动填写**：支持穿透视频号后台 `shadowRoot` 完成视频上传与解析等待、3:4 封面替换、`1️⃣ 2️⃣ 3️⃣ 4️⃣` 分段描述与 `#话题` 标签激活、账号现有合集智能语义匹配（如 `AGI`）、原创声明协议弹窗确认及 `无需标注` 配置。
- **严格安全红线**：全程**仅点击「保存草稿」**，严禁误触「发表」按钮，确保主理人拥有最终人工审核发布权。

## 目录结构

```text
wechat-channels-video-publisher/
├── SKILL.md                                # Agent 触发入口与四步执行流程
├── README.md                               # 项目说明与使用方法
├── references/
│   └── publish-draft-playbook.md           # 视频号后台表单字段基准、重暂存铁律与 8 步浏览器细则
└── scripts/
    └── stage_draft_uploads.py              # 短标题 ≤16 字预检与 browser_sandbox/uploads 暂存脚本
```

## 快速调用

1. 将本仓库放置或软链至 Agent 技能目录（如 `~/.gemini/config/skills/wechat-channels-video-publisher` 或 `~/.agents/skills/wechat-channels-video-publisher`）。
2. 在对话中对已生成好的单集目录直接发出指令：
   > “把这个单集自动上传到微信视频号草稿箱”
