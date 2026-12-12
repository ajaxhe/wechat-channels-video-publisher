---
name: wechat-channels-video-publisher
description: >-
  微信视频号创作者后台（channels.weixin.qq.com）自动上传与草稿保存子技能。
  通过内置浏览器自动打开视频号发表动态页（未登录时引导用户微信扫码登录并在原标签页续传），
  自动上传 9:16 视频成片、3:4 封面图、分段视频描述与话题标签、≤16字短标题，
  结合现有合集列表智能匹配最佳合集，勾选原创声明、设置视频标注为无需标注，并安全保存草稿。
  当用户提到「上传视频号草稿」「自动发布视频号草稿」「保存到视频号草稿箱」「把视频传到视频号后台」时调用。
---

# 微信视频号自动上传与草稿发布助手（wechat-channels-video-publisher）

本技能通过内置 `browser` 子代理操作**微信视频号助手后台**（`https://channels.weixin.qq.com/platform/post/create`），将本地生成的单集视频产物（`out/video.mp4`、`out/cover.png`、`post.md`）全自动填入后台表单并**安全保存为草稿**。既可作为 `wechat-channels-video-maker` 流水线的 **P5 收尾子技能**衔接调用，也可针对任意已有单集目录独立运行。

---

## 执行步骤（必读手册与脚本）

1. **完整阅读操作手册**：执行前必须先用 `read_file` 阅读 [publish-draft-playbook.md](./references/publish-draft-playbook.md)，严格遵守其中的**“只存草稿禁点发表”**安全红线、**`<wujie-app>` `shadowRoot` 微前端穿透提示**，以及**“`browser_sandbox/uploads/` 重暂存铁律”**。
2. **暂存上传文件并校验 ≤16 字短标题**：
   运行本技能自带的 [stage_draft_uploads.py](./scripts/stage_draft_uploads.py)，校验短标题 `≤ 16` 字符并将成片与 3:4 封面复制到当前会话的 `<Artifact Directory Path>/browser_sandbox/uploads/`：
   ```bash
   python3 ~/.gemini/config/skills/wechat-channels-video-publisher/scripts/stage_draft_uploads.py \
     --episode-dir <单集工程目录> \
     --artifact-dir <当前会话 Artifact Directory Path>
   ```
3. **委派 `browser` 子代理（`Model: "flash"`）**：
   - 访问 `https://channels.weixin.qq.com/platform/post/create`；
   - 如无登录态（跳转至 `/login.html`），立即暂停并保持登录标签页开启，引导用户在浏览器面板微信快捷登录或扫码；**用户确认已登录后，主代理必须先重新运行一次 `stage_draft_uploads.py` 恢复上传暂存文件，再用 `send_message` 唤醒原 `conversationId` 在同一标签页续传**；
   - 依次完成：穿透 `<wujie-app>` `shadowRoot` 上传 `episode_video.mp4`（等待 100% 解析完成）→ 点击封面 `编辑` 上传 `episode_cover.png`（3:4）→ 填入 `1️⃣ 2️⃣ 3️⃣ 4️⃣` 空行分段视频描述并激活末尾 `#话题` → 填入 `≤ 16` 字短标题并校验无红字报错 → 打开 `添加到合集` 读取账号现有合集并语义匹配最佳合集 → 保持 `不定时` → 勾选 `声明原创`（含自动勾选原创权益弹窗协议并确认）→ 确认 `视频标注` 为 `无需标注` → 点击 **`保存草稿`**（严禁点击 `发表`）。
4. **核验与交付**：对照系统 `BROWSER_HOST_FACTS` 核实保存结果与截图后，向用户汇报已保存的草稿详情（短标题、命中的合集名、原创与标注状态）并附上 `post.md` 中的置顶核查评论供正式发表后自评置顶。
