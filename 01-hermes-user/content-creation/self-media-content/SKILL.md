---
name: self-media-content
description: 顺德凉菜店自媒体内容创作全流程 — 日常吐槽方向、标题公式、视频工具链、剧本结构、提示词库。调用此 skill 时自动加载用户 AI 工具箱记忆。
category: content-creation
---

# 自媒体内容创作 — 顺德凉菜店

## 写作风格参考
用户的写作调性记录在 `references/user-writing-voice.md` — 短句、口语化、情感先行、结尾带梗。出稿前先看，避免写成教科书。

## 核心定位
- **账号方向**：日常吐槽（非标准美食教程、非纯探店）
- **核心理念**：内容做好了自然卖产品，价格标签不重要。好内容本身就是最好的销售。
- **差异化**：不做"宠物+店铺"cliché，做有结构化的系列内容
- **对标参考**：不局限于本地，可参考全国级内容

## 内容结构（日常吐槽系列）

### 15秒短视频结构
```
0-3s    冲突开场（顾客奇葩要求/食材翻车/天气暴躁）
3-8s    吐槽过程（表情夸张 + 方言梗 + 真实情绪）
8-12s   反转/解决（其实菜很好吃/客人被说服/自有解法）
12-15s  产品露出（凉拌菜特写 + 招牌酱油红油 + 店铺信息）
```

### 宠物+产品互动结构

**铁则：不要硬打广告。** 用户偏好自然互动感——宠物拿着产品在店门口自然跳舞/吃东西，店铺做背景，不做强制产品露出。硬广结构已被用户否决（"太简单粗暴了"）。

```
0-3s    旺财叼着炸串在店门口小幅度扭动跳舞
3-8s    正在啃炸串，吃得很香
8-12s   看到镜头，叼着剩下的炸串继续摇头晃脑
12-15s  店铺招牌做背景，自然收尾，不做硬广口播
```

**自然互动结构（用户指定）**：
```
- 旺财拿着炸串跳舞（店门口，自然场景）
- 正在吃炸串，突然看到镜头
- 看到镜头后继续叼着炸串跳舞
- 店铺做背景，不强制广告露出
```

### 对标分析：拍摄素材清单（用于 Seedance 图生视频）

给用户生成 Seedance Prompt 前，必须先确认素材是否齐全：

| 素材 | 用途 | 拍摄要求 |
|------|------|---------|
| 旺财正面站姿 | 主体参考 | 看镜头，全身，白天自然光 |
| 旺财侧面叼东西 | 叼串动作种子图 | 叼着炸串/玩具，侧脸 |
| 旺财抬头表情 | 看到食物反应 | 眼睛睁大、张嘴、伸舌头各一张 |
| 旺财蹲坐姿势 | 场景搭建 | 店门口蹲着，自然 |
| 门头招牌 | 背景/结尾 | 能看到店名+地址 |
| 店门口全景 | 场景背景 | 包含门+招牌+周边 |
| 炸串成品特写 | 产品展示 | 冒热气，油光可见 |

## 标题公式（已验证）

| 类型 | 公式 | 示例 |
|------|------|------|
| 日常吐槽型 | 顺德人别划走！[店名]老板又[事件] | 顺德人别划走！这家凉菜店老板疯了... |
| 倒计时型 | 在容桂开凉菜店第XX天，今天[事件] | 在容桂开凉菜店第30天，今天又被顾客气笑 |
| 对比型 | [自制]VS[成品]，差距[程度] | 自制酱油VS超市酱油，差距大到我想哭 |
| 好奇型 | 做了X年凉菜，才发现[真相] | 做了5年凉菜，才发现秘诀不是辣椒油 |
| 情绪型 | [时间]+[强烈情绪]+[结果] | 凌晨4点起床熬酱油，值不值？ |

---

## 使用前提

**重要：用户偏好实际工具/技能，而非从工具中提取的内容。**
当用户提到一个外部技能/工具时，优先尝试安装它本身（`npx skills add`、`npm install`、`git clone`），而不是从中提取提示词/模板放到本技能中。安装失败时才退而提取结构参考。

---

## Seedance 2.0 提示词结构

已安装 `seedance-forge` skill（2,269 条真实提示词语料），含搜索脚本。需要搜索示例时加载该 skill。以下为快速参考结构。

### 标准模板
```
[REQUIRED] 一句话场景设定。主体、地点、氛围。
[REQUIRED] 动作描述。按顺序发生了什么。
[REQUIRED] 运镜: [镜头类型], [运动方式], [构图]。
[OPTIONAL] 光线: [质感与光源]。
[OPTIONAL] 风格: [视觉基调, 色调, 时代]。
[OPTIONAL] 技术参数: [时长]s, [fps]fps, 无字幕。
```

### 镜头术语对照
| 术语 | 说明 |
|------|------|
| tracking shot | 跟拍，保持距离和构图 |
| wide shot | 全景，建立位置和规模 |
| close-up | 特写，强化情感或视觉冲击 |
| POV | 第一人称视角 |
| handheld | 手持晃动，紧迫/真实感 |
| shallow depth of field | 浅景深，突出主体 |

### Seedance 结构化 Prompt（推荐，比散文稳定）
```
Subject: 年轻厨师，白色厨师服
Environment: 开放式日式厨房，暖色灯光
Style: 电影级商业广告，浅景深
Camera: 35mm镜头，缓慢推进
Action: 裹粉→下锅→炸制→气泡翻滚→成品展示
Timeline: 0-3s裹粉，3-6s下锅，6-10s特写，10-15s成品
```

### 真实语料食品类 Prompt 示例

**章鱼烧（夜市）**
```
阳気な日本の屋台店主が、熱い鉄板でたこ焼きをひっくり返す。
衣がジュージュー音、タコと紅生姜が顔を出す。
暖かい提灯が灯る賑やかな夜祭り。
マクロ接写とハンドヘルドショット交互。
鮮やかな祭り夜市スタイル、食欲をそそるムード。
```

**厨房极速烹饪**
```
Cinematic super-speed cooking commercial.
High-energy mood, shallow depth of field.
Warm kitchen amber, vibrant ingredient colors.
Fast sizzling, rapid chopping, speed-ramp whoosh.
```

**温馨烘焙**
```
Warm cinematic kitchen, girl baking a cake.
Sunlight streams through window, golden light.
Close-up and wide kitchen views alternating.
Cozy, nostalgic, golden hour lighting.
```

### 即梦 App 提示词输出格式

用户用即梦（Seedance 2.0）app 直接测试，偏好**可直接复制粘贴的提示词**。输出时提供 2-3 个版本供挑选：

| 版本 | 适用场景 | 格式 |
|------|---------|------|
| 中文直白版 | 首选，app 直接粘贴 | 自然段落，按「画面+镜头+氛围」顺序 |
| 结构化版 | 需要精确控制镜头 | Subject/Environment/Style/Camera/Action/Timeline 分段 |
| 极简版 | 快速试效果 | 一句话概括核心元素 |

每个版本前标注清晰（Prompt 1 / Prompt 2 / Prompt 3），不混合大段叙述。

### 宠物跳舞 + 炸串 Prompt 模板（已验证）

场景：旺财（胖橘猫）在店门口，叼着炸串跳舞，自然互动，不做硬广。

**中文直白版（首选）：**
```
胖橘猫旺财戴着厨师帽，蹲在顺德容桂严地街凉菜店门口，嘴里叼着一串刚出锅的炸鸡串。它一边小幅度扭动身体像跳舞一样，一边低头啃串。突然抬头看向镜头，眼神呆萌，然后继续叼着炸串摇头晃脑。背景是店铺招牌和暖色灯光，油光闪闪的鸡肉串冒着热气。电影级美食广告风格，高饱和食欲感，浅景深，9:16竖屏，15秒。
```

**结构化版（精确控制）：**
```
Subject: 胖橘猫旺财，戴白色厨师帽，叼着一串炸鸡串
Environment: 顺德凉菜店门口，暖色灯光，店铺招牌可见
Style: 电影级美食广告，高饱和，食欲感强，浅景深，真实感
Camera: 中景固定→轻微手持晃动跟拍
Action: 蹲坐→叼串扭动身体→低头啃串→抬头看镜头→继续摇头晃脑
Timeline: 0-3s开始扭动，3-8s啃串，8-12s抬头看镜头，12-15s继续跳舞
Audio: 欢快BGM + 咀嚼音效
9:16竖屏，15秒
```

**极简版（快速试效果）：**
```
胖猫旺财在凉菜店门口叼着炸鸡串跳舞，边啃边扭，突然抬头看镜头，暖色食欲感，9:16 15秒
```

**多镜头拼接版（更自然）：**
```
[Shot 1] 旺财蹲在店门口，手里叼着整串炸鸡串，开始小幅度扭动身体像跳舞
[Shot 2] 镜头拉近特写，它低头啃串，嘴角沾油
[Shot 3] 突然抬头看镜头，眼神呆萌，继续叼着剩下的炸串摇头晃脑
[Shot 4] 背景可见店铺招牌，暖色灯光，鸡肉串油光闪闪
Style: 电影级美食广告，高饱和，浅景深，真实感
Camera: 中景→特写→中景推拉
Timeline: 0-5s Shot 1, 5-8s Shot 2, 8-12s Shot 3, 12-15s Shot 4
9:16竖屏，15秒
```

**即梦 App 使用流程（用户实际工作流）：**
1. 打开即梦 App
2. 选「文生视频」或「图生视频」
3. 粘贴上面的 Prompt
4. 生成后下载保存
5. 用剪映/CapCut 加字幕配乐

**铁则：** 不要硬广。店铺做背景，自然互动——宠物拿着食物跳舞/吃东西，不做强制产品口播。

## 凉菜店专属 Prompt 模板（直接套用）
```
Subject: 凉菜店老板在顺德厨房，展示自制酱油和红油
Environment: 开放式厨房暖色灯光，新鲜蔬菜，招牌凉菜
Style: 电影级美食广告，食欲感高饱和，浅景深
Camera: 微距特写酱油淋菜，慢动作红油渗入
Action: 切菜→淋酱油→浇红油→撒粉→搅拌→品尝
Timeline: 0-3s备菜，3-6s淋酱慢动，6-10s搅拌光泽，10-15s顾客反应
```

### Seedance 2.0 4幕广告模板（食品版）
```
画面9:16，15秒餐饮广告，食欲感风格
0-3s：问题/需求引发，吸引注意力（建立场景，暖色光线）
3-8s：产品展示，多角度演示（微距特写+慢动作，咀嚼声效）
8-12s：使用效果，享受瞬间（反应捕捉，场景切换）
12-15s：品牌号召，店铺信息（品牌标识，行动引导）
禁止：文字、字幕、LOGO、水印、虚假宣传
```

---

## 视频后期处理工具（外部 Skill）

| 工具 | 功能 | 安装 | 依赖 |
|:----|:----|:-----|:-----|
| **VideoCuts-skills** | 口播视频自动剪口误/静音/语气词 | Claude Code | Python3.8+ FFmpeg ~5GB模型 |
| **Video-Use** | 对话式视频编辑（粗剪/调色/字幕） | Claude Code | ElevenLabs API Key + FFmpeg |

**注意**：以上为 Claude Code / 通用 Agent Skill，用 `npx skills add <repo> -y` 安装到 `C:\\\\.agents\\\\skills\\\\`。Hermes 可通过 `skill_view` 读取。当前已安装的 Seedance 相关 skill 见 `references/installed-video-skills.md`。

**外部工具引用：**
- **hyperframes** — HTML视频合成skill（片头/字幕/叠画/动效）。Hermes内置hub skill，无需单独安装。`skill_view(name='hyperframes')` 加载。
- **cheat-on-content** — https://github.com/XBuilderLAB/cheat-on-content。内容创作辅助工具，涵盖文案结构/钩子设计/内容框架。用户已安装到`.agents/skills/`目录。配合`dbs-content`+`dbs-hook`使用。

**补充：hyperframes（视频后期合成）**
Hyperframes 是 Hermes 内置的视频合成 skill——做片头/字幕/叠画/动效卡片/口播视频合成。用 HTML 作为视频源，输出 MP4/WebM。搭配 Seedance 生成的素材使用（Seedance 出镜头→HyperFrames 拼接+加字幕配乐）。不需要单独安装，直接在当前会话加载 `skill_view(name='hyperframes')` 即可。

**"Cheat on content" — https://github.com/XBuilderLAB/cheat-on-content**
内容创作辅助工具，GitHub 开源项目，用户已安装到 Codex。涵盖文案结构、钩子设计、内容框架等创作辅助功能。配合 `dbs-content`（内容诊断）+ `dbs-hook`（开头优化）+ `dbs-xhs-title`（标题公式）三条 Hermes pipeline 使用效果最佳。

### 完整技能清单
所有内容创作相关 skill 见 `references/installed-skills-inventory-20260617.md`。

## 屏幕录制备选方案（对标参考素材采集）

优先用录屏代替爬虫获取对标视频素材。

**脚本路径**: `C:\Users\Amos\Videos\record-ref.ps1`

**核心命令**:
```powershell
C:\Users\Amos\Videos\record-ref.ps1 -Seconds 2100 -FullScreen
```

**参数**:
| 参数 | 默认 | 说明 |
|------|------|------|
| -WindowTitle | Chrome | 窗口标题关键字（坑：非Chrome窗口常找不到标题，此时用-FullScreen） |
| -Seconds | 30 | 录制时长（秒） |
| -FullScreen | off | 全屏录制（录微信/视频号首选，省去找标题的麻烦） |
| -WithAudio | off | 录制系统音频 |
| -Label | 空 | 文件名标签 |

**输出**: `C:\Users\Amos\Videos\references\`

**推荐编码参数**: `-draw_mouse 1 -pix_fmt yuv420p -movflags +faststart -crf 28 -preset ultrafast`

**依赖**: ffmpeg（已装）, PowerShell（自带）, VB-Cable（录声音可选）

### 录微信/视频号

默认 `-WindowTitle "Chrome"`，微信不是 Chrome，直接跑会报找不到窗口。两种解法：

1. **-FullScreen（推荐）** — 录整个桌面，把微信窗口放最前激活即可。
2. **找窗口标题** — `ffmpeg -f gdigrab -framerate 10 -i title="" -t 1 -f null - 2>&1 | findstr "Window"` 看到标题后传给 -WindowTitle

### 长时间录制换算

| 时长 | -Seconds 值 |
|------|-------------|
| 20分钟 | 1200 |
| 30分钟 | 1800 |
| 35分钟 | 2100 |
| 1小时 | 3600 |

长时间录制文件体积参考：1080p 全屏 × 30fps × 35分钟 ≈ 1.5-2GB。磁盘空间够用。

---

## 视频创作工具链

### 工具选型原则（经验教训）

**GitHub Skills 生态现状（2026年6月调研结论）：**
- 大部分 "skills" = 结构化 Prompt 模板（YAML + Markdown），不是真正的插件
- 60% 的 skills 仓库超过 6 个月未更新
- 核心价值在于方法论本身，不是 skill 这个载体
- MCP（Model Context Protocol）是真正有价值的接口标准，提供函数调用级别的工具集成
- 参考：`references/github-skills-ecosystem-assessment.md`

**推荐优先级：**
1. 自己的方法论 + 结构化 Prompt（最靠谱）
2. MCP Server 做真正的工具集成（filesystem/brave-search/puppeteer 等）
3. GitHub Skills（价值有限，仅作参考）

### 素材获取策略：录屏 vs 爬虫

用户偏好：**录屏优先于爬虫**。一天到晚做爬虫不好——录屏更简单、更稳定、更合法。

Windows 录屏方案（自动/脚本化）：

| 方案 | 推荐度 | 说明 |
|------|--------|------|
| **ffmpeg gdigrab** | ⭐⭐⭐ | 一行命令，可指定窗口/区域，可脚本化 |
| **OBS + obs-websocket** | ⭐⭐ | 高质量录制，API 控制场景切换 |
| **Win+G Game Bar** | ⭐ | 临时手动录制 |

ffmpeg 示例：
```powershell
# 录全屏 30fps
ffmpeg -f gdigrab -framerate 30 -i desktop output.mp4

# 录指定窗口
ffmpeg -f gdigrab -framerate 30 -i title="抖音" output.mp4

# 指定录制区域（偏移量+分辨率）
ffmpeg -f gdigrab -framerate 30 -offset_x 0 -offset_y 0 -video_size 1920x1080 -i desktop output.mp4
```

可配合 cronjob 定时录制（如每天录 5 分钟抖音热门）。


### 已安装的 AI 视频 Skill（C:\.agents\skills\）

| Skill | 功能 | 加载方式 |
|:------|:-----|:---------|
| **seedance-cli** | Seedance CLI：生成/跟踪/下载/管理视频 | `skill_view(name='seedance-cli')` |
| **seedance-prompt-en** | 即梦 Seedance 2.0 视频提示词编写 | `skill_view(name='seedance-prompt-en')` |
| **seedance-2.0-prompter** | Seedance 2.0 多模态提示词构建 | `skill_view(name='seedance-2.0-prompter')` |
| **prompt-optimizer** | 57种框架优化提示词，A/B对比测试 | `skill_view(name='prompt-optimizer')` |
| **ai-video-generation** | Veo/Seedance/Wan/Grok 多平台视频生成 | `skill_view(name='ai-video-generation')` |
| **veo-3.2-prompter** | Google Veo 3.2 提示词 | `skill_view(name='veo-3.2-prompter')` |
| **text-to-video / image-to-video** | 文生视频 / 图生视频 | `skill_view(name='text-to-video')` |
| **seedance-forge** | 2,269条真实提示词参考库 | `skill_view(name='seedance-forge')` |
| **hyperframes** | HTML视频合成：片头/字幕/叠画/动效/音视频合成 | `skill_view(name='hyperframes')` — Hermes内置hub skill |

用法：加载后执行 `python scripts/search.py "关键词"`（seedance-forge）或直接问 skill 内容。

### HyperFrames（HTML 视频合成）

**功能**：用HTML做视频——片头动画、字幕条、社交overlay、口播头像+文字叠画、音频响应动效、shader转场。输出MP4/WebM。

**适用场景**：
- 给Seedance生成的视频加片头片尾
- 口播视频+文字字幕合成
- 产品展示卡+配料表动画
- 宠物视频加搞笑字幕/特效

**典型用法**：
1. 写HTML（含CSS动画和JS时间轴）
2. 加载 hyperframes skill → 自动渲染为MP4
3. 输出合并到最终成片

### 模型调度清单
| 任务 | 首选 | 备选 |
|------|------|------|
| 写剧本/口播稿 | Claude | — |
| 视频生成（实拍素材） | Seedance 2.0 | 可灵Kling |
| 视频后期合成（片头/字幕/叠画） | HyperFrames | 剪映 |
| 语音克隆/配音 | MiniMax speech 2.8 HD | 千问3 TTS |
| 数字人口播 | 十六数字人（4K） | — |
| 音视频转逐字稿 | Gemini Flash | 通义听悟 |
| 生图高品质 | Midjourney Pro | — |
| 生图中文字 | GPT Image 2 | Nobanana2(Flux) |
| 需求路由 | 千问3（硅基流动） | — |

## 剧本结构模板

### 模板1：日常吐槽
```
【冲突开场】"我今天真的要被气笑了..."
（后厨忙碌，切菜拌菜，表情夸张）
"有个客人点凉拌菜非让我加肉..."
"我说素菜就是素菜，要肉去隔壁"
【反转】"结果他尝了一口，直接买了三份"
（凉拌菜成品特写）
"酱油是自己熬了三天的，红油独家配方"
"吃过的人都说有回味"
【产品露出】"顺德容桂严地街，[店名]"
"报暗号'旺财'送小菜一份"
```

### 模板2：宠物+产品
```
（旺财蹲店门口，配乐起，跳舞）
（闻到香味，转头看厨房）
"旺财：嗯？什么味道这么香？"
（鸡肉串/凉菜特写）
"旺财已经守着不让走了"
"想吃？来店里找我"
"顺德容桂严地街，[店名]"
```

## 对标账号研究指南

### 推荐参考账号

用户上次筛选后认可可参考的宠物+美食类账号：

| 账号 | 平台 | 看点 | 值得学的 |
|------|------|------|---------|
| **尿尿是只猫** | 抖音 2000W+ | 猫咪吃播+日常互动 | 猫咪表情捕捉，节奏感 |
| **金毛蛋黄** | 抖音 1000W+ | 狗吃播，宠物+食物互动 | 宠物+食物的剪辑方式 |
| **喵掌柜** | 抖音/小红书 | 猫在店铺场景，拟人感强 | 店铺+宠物结合 |
| **王铁锤** | 抖音 | 宠物在餐饮店日常 | 自然的拍摄角度 |
| **花轮** | 抖音 | 猫咪跳舞+吃东西 | 卡点剪辑节奏 |

**搜索技巧：** 在抖音搜"顺德猫"、"容桂美食"、"佛山宠物"找本地场景对路的账号。

### 模仿颗粒度检查表

拆解对标视频时，逐项记录：

| 维度 | 对标号 | 用户 |
|------|--------|------|
| 前3s怎么开场 | | |
| 宠物出镜方式 | | |
| 音乐类型 | | |
| 视频时长 | | |
| 标题格式 | | |
| 结尾引导 | | |
| 发布频率 | | |

**原则：** 不一致的地方就是问题。每个不一致都得解释为什么不一样。

### GPT二审工作流（用户铁律）

用户习惯让 GPT 二审所有产出。工作流：

```
1. 用户给出需求 → Agent 产出内容（脚本/说明/方案）
2. 用户发去给 GPT 审查 → GPT 返回改进建议
3. 根据 GPT 反馈修改 → 给用户看最终版 → 用户确认
```

**铁则：** 输出时直接给内容，不附带"你再看看/可以吗"等冗余话术。用户要的是可直接讨论的交付件。标注清楚版本（如 V1 / V2 改进版）。

#### 录屏常见问题

**录出来的视频没声音：**
- `-WithAudio` 依赖虚拟音频设备（VB-Cable 或 Windows 立体声混音）
- 没装的话录音轨为空，视频无声
- 解决：装 VB-Cable（https://vb-audio.com/Cable/）或启用立体声混音

**倒计时看不到：**
- 切到目标窗口后控制台输出不可见
- 脚本只有 `Write-Host` 倒计时，切窗口后用户看不到还剩几秒
- 改进：使用 `[Console]::Beep()` 做声音提示

**跑脚本提示找不到文件：**
- 要从 `C:\Users\Amos\Videos\` 目录下跑，或用完整路径
- 错误：`.\record-ref.ps1 : 无法将项识别为 cmdlet`
- 修复：`cd C:\Users\Amos\Videos` 或 `C:\Users\Amos\Videos\record-ref.ps1`

### 用户偏好：命令输出格式

该用户对命令输出有强烈偏好：
- **优先给一行就能复制的命令**，不要分段解释
- 命令失败时直接给修复后的命令，不要问"是不是这个原因"
- 不要在命令后加冗余话术（"你看行不行" / "试试这个"）
- 用独立的代码块，方便选中复制

### 录屏对标工作流（推荐）

替代爬虫方案——用小工具录屏收集对标素材：

```
1. 打开对标账号的视频页面
2. 运行录屏脚本（C:\Users\Amos\Videos\record-ref.ps1）
3. 3秒倒计时切换到目标窗口
4. 自动录30-60秒，存到 Videos\references\
5. 回头有时间再整理入库
```

录屏脚本用法：
```powershell
# 基本录制
.\record-ref.ps1

# 指定时长和窗口
.\record-ref.ps1 -Seconds 15 -WindowTitle "抖音"

# 全屏录制加标签
.\record-ref.ps1 -FullScreen -Seconds 60 -Label "对标_金毛蛋黄"
```

### 手机录屏：scrcpy 工作流（微信视频号采集）

当手机端（微信视频号/抖音/小红书）内容需要自动录制时，使用 scrcpy（Android 投屏工具）通过 adb 控制手机并录屏。

#### 工具链
```
D:\scrcpy\scrcpy-win64-v3.2\
  ├── scrcpy.exe          ← 投屏 + 录屏
  ├── adb.exe             ← 控制手机（点击、返回）
  ├── channel-recorder.ps1 ← 自动化脚本（自动点击+录+切）
  ├── record-simple.ps1   ← 纯录屏脚本（手动翻+自动切）
  ├── calibrate.ps1       ← 坐标校准工具
  └── configs\
       └── 频道名.json    ← 坐标+时长配置
```

#### 方案A：纯录屏 + 后裁剪（推荐，最稳定）

**适用场景**：自动点击不靠谱（微信推荐流干扰、坐标不准）

**脚本**：`D:\scrcpy\scrcpy-win64-v3.2\record-simple.ps1`

**流程**：
1. `.\\record-simple.ps1 频道名` → 按 Enter 后 scrcpy 开始录屏
2. 手机上一个一个手动点播视频
3. 全部播完 → Ctrl+C 停止录制
4. AI 根据已知时长自动裁剪（不需要再记开始时间）

**录屏参数（480P / 720P 调整）**：
- `--max-size=720` — 720P，清晰够看结构图文字
- `--max-size=480` — 480P，更小文件，但小字可能模糊
- `--video-bit-rate=1.5M` — 码率，720P结构图建议1.5M以上
- `--no-audio` — 不录手机声音
- `--no-window` — 不显示投屏窗口，节省CPU

**已知坑点**：
- `$proc.Kill()` 直接终止 scrcpy 会**损坏 MP4 文件**（moov atom 丢失，无法修复，`ffprobe` 报 `moov atom not found`）
- ✅ 修复：先 `CloseMainWindow()`，等3秒，再 Kill
- 录屏时建议加 `--no-window` 不显示投屏窗口，节省资源
- **PowerShell 脚本编码坑**：用 Python `execute_code` 写 `.ps1` 文件时，必须用 `encoding='utf-8-sig'`（带 BOM），否则中文字段会乱码 → PowerShell 报 `Unexpected token` 语法错误
- **PowerShell 不支持 `&&`**：用户从 bash 习惯用 `&&` 链命令 → PowerShell 报 `InvalidEndOfLine`，改为 `;` 分隔

#### 方案B：自动点击 + 录屏（坐标校准后可用）

**适用场景**：网格布局稳定的主页（缩略图行列规整，无推荐流干扰）

流程：
1. 截手机主页图 → 发给 Kimi → 读出每个缩略图的 (X,Y) 坐标和时长
2. `calibrate.ps1 X Y` 先验证坐标（看手机是否点到正确位置）
3. 写入配置 `configs\频道名.json`：
   ```json
   {
     "columns": [180, 540, 900],
     "rows": [380, 830, 1280, 1730],
     "durations": [187, 176, ...],
     "channelName": "频道名"
   }
   ```
4. `.\channel-recorder.ps1 频道名` 开始自动录制

**已知坑点**：
- 微信自动推荐相关视频 → 播完后脚本按返回可能退不回去
- ✅ 修复：播完后按 **两次** `keyevent 4`（第一次退推荐，第二次退回主页）
- 坐标未校准就开跑 → 所有视频全录废
- scrcpy 启动慢，截图→坐标→录屏的工作流约30分钟

#### 录屏 vs 爬虫选择原则

| 场景 | 推荐方式 |
|------|---------|
| 参考对标视频内容结构 | 录屏（简单，稳定） |
| 获取视频文件做二次剪辑 | 下载（yt-dlp等） |
| 看评论区风向 | 手动刷或爬虫 |
| 定时监控趋势 | puppeteer MCP |

### 写吐槽类口播稿
```
你在顺德开凉菜店，性格直爽。今天发生了：[事件]。
写15秒口播稿：
1. 开头3秒抓住注意力
2. 带方言感/市井感
3. 真实不煽情
4. 自然引出招牌（自制酱油+红油）
```

### 写标题
```
为以下视频生成5个标题：
内容：[描述]
风格：日常吐槽/有情绪
要求：带数字/冲突/好奇词，20字以内
```

### 视频结构优化
```
分析脚本节奏：
[粘贴脚本]
评估：①前3秒有钩子？②中间有情绪起伏？③结尾有记忆点？
```

### 凉菜产品描述
```
自制酱油（熬三天）+ 红油（独家配方）+ 调味粉（有回味）
素食凉拌菜，清爽不腻
```

## 内容方向
| 方向 | 示例标题 |
|------|---------|
| 日常吐槽 | "今天又遇到一个让我无语的客人" |
| 产品展示 | "凌晨4点熬酱油，值不值？" |
| 宠物互动 | "我家猫比我还会做生意" |
| 行业揭秘 | "做了10年凉菜，告诉你超市凉菜为什么不好吃" |

## 外部内容创作工具

| 工具 | 用途 | 链接 |
|------|------|------|
| **cheat-on-content** | 内容创作辅助/提示词库 | https://github.com/XBuilderLAB/cheat-on-content |
| **gpt4o-image-prompts** | GPT-4o 图像提示词 | https://github.com/songguoxs/gpt4o-image-prompts.git |

## 输出路径
- 稿子：`C:\AI\Knowledge\Video\scripts\`
- 成品：`C:\Users\Amos\scribe-transcribe\downloads\videos\`
- 数据：`C:\AI\Knowledge\Video\analytics\`