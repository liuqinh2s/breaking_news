# MemeCloud - 土狗取名灵感平台

实时分析 BSC 链上土狗币命名趋势，通过 AI 提取关键词、分类叙事、生成故事，为发射土狗的用户和追逐新闻热点的自媒体人提供灵感。

## 功能

- **命名词云** — 词频越高越大，支持中文/英文筛选
- **热门命名 TOP 20** — 按出现频次排行
- **命名热度气泡图** — 频次 × 持有人数交叉分析
- **叙事分类** — AI 自动归类为科技/AI、热点事件、币安生态等方向
- **背后的故事** — 时间轴展示热门 Meme 的叙事来源
- **发币时间热力图** — 分析最佳发射时间窗口
- **关键词矩阵树图** — 关键词占比可视化

## 数据流

```
token_trader (data branch)
        |
   fetch_data.py    → data/raw_tokens.json    (拉取链上扫描数据)
        |
   analyze.py       → data/analyzed.json      (DeepSeek 分析关键词/分类/故事)
        |
   build.py         → site/index.html         (生成静态页面)
        |
   GitHub Pages                                (自动部署)
```

## 本地开发

```bash
pip3 install -r requirements.txt

# 1. 拉取数据
python3 src/fetch_data.py

# 2. AI 分析（需要 DeepSeek API Key）
export DEEPSEEK_API_KEY=your_key_here
python3 src/analyze.py

# 3. 构建网站
python3 src/build.py

# 4. 本地预览
cd site && python3 -m http.server 8000
```

## GitHub Actions 自动部署

1. Fork 本仓库
2. 在 Settings → Secrets → Actions 中添加 `DEEPSEEK_API_KEY`
3. 在 Settings → Pages 中选择 Source 为 "GitHub Actions"
4. 手动触发 workflow 或等待定时执行（每 6 小时）

## 配置

- 数据源: [liuqinh2s/token_trader](https://github.com/liuqinh2s/token_trader) 的 `data` 分支
- LLM: DeepSeek Chat（无 API Key 时自动降级为规则提取）
- 更新频率: 每 6 小时（可在 `.github/workflows/build.yml` 中修改 cron）
