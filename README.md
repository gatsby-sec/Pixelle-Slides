# Pixelle-Slides

## 简介

嘿，给你介绍个小工具：Pixelle-Slides。你给它一个主题，它帮你把一整份 PPT 写好——大纲、要点、演讲稿、配图，全自动。本质就是 LLM 写文字、图像 API 配图、python-pptx 拼成可下载的 .pptx，省去你从空白幻灯片开始死磕的痛苦。

适合做汇报、做分享、做课件，或者就是想偷懒的时候用一下。

## 特性

- 一句话主题，直接出整份 PPT
- 大纲、要点、演讲稿一起生成，不只是堆标题
- 每页自动配图，左文右图的清爽布局
- 演讲稿写进备注栏，上台直接念
- Streamlit 界面，本地点点鼠标就能跑
- 输出标准 .pptx，PowerPoint / Keynote / WPS 都能打开

## 安装

需要 Python 3.11+，推荐用 uv 管理依赖。

```bash
git clone <repo>
cd Pixelle-Slides
uv sync
cp .env.example .env
# 把 .env 里的 OPENROUTER_API_KEY 换成你自己的
```

没装 uv 的话也可以用 pip：

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## 使用

### Web 界面（推荐）

```bash
bash start_web.sh
```

浏览器打开 Streamlit 给的地址，左边填主题、选页数、选风格，点 Generate 就行。

### 代码调用

```python
from pixelle_slides.core import generate_presentation

result = generate_presentation(
    topic="人工智能在教育中的应用",
    slide_count=8,
    language="zh",
    style="business",
    audience="高校教师与学生",
)
print(result["pptx_path"])
```

## 配置

`.env` 里的几个关键变量：

| 变量 | 说明 | 默认 |
| --- | --- | --- |
| OPENROUTER_API_KEY | OpenRouter 的 key，文本和图像都走它 | 必填 |
| OPENAI_BASE_URL | 兼容 OpenAI 的接口地址 | https://openrouter.ai/api/v1 |
| LLM_MODEL | 写大纲用的模型 | anthropic/claude-sonnet-4-6 |
| IMAGE_MODEL | 配图用的模型 | google/gemini-2.5-flash-image-preview |
| OUTPUT_DIR | 输出目录 | ./output |

## 工作原理

整条流水线就四步：

1. **输入** — 主题、页数、语言、风格、受众
2. **大纲** — LLM 输出一份 JSON：每页有标题、要点、演讲稿、配图 prompt
3. **配图** — 把每页的 image_prompt 丢给图像模型，拿回 PNG
4. **拼装** — python-pptx 拼出封面页 + 内容页，左文右图，演讲稿放进备注

最后产物在 `output/<时间戳>/` 下：
- `presentation.pptx` — 主交付物
- `outline.json` — 大纲数据，方便你二次加工
- `slides_preview/` — 每页的配图 PNG

## 许可证

Apache License 2.0
