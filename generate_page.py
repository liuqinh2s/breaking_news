import json
import os
from datetime import datetime
try:
    from openai import OpenAI
    has_openai = True
except ImportError:
    has_openai = False

def analyze_with_llm(data):
    if not has_openai:
        print("OpenAI not available, using mock analysis")
        return generate_mock_analysis(data)
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key:
        print("OPENAI_API_KEY not set, using mock analysis")
        return generate_mock_analysis(data)
    
    client = OpenAI(api_key=api_key)
    
    wordcloud_samples = [item[0] for item in data.get('wordcloud', [])[:30]]
    trending_samples = [item['name'] for item in data.get('trending', [])[:10]]
    
    prompt = f"""
    你是一个加密货币市场分析专家，专注于 Meme 币和土狗币的命名趋势分析。

    基于以下数据，请提供：
    1. 当前热门叙事主题（3-5个）
    2. 每个主题的简要分析
    3. 潜在的投资机会提示

    热门命名词汇：{wordcloud_samples}
    热门趋势：{trending_samples}

    请用中文回复，格式为JSON：
    {{
        "themes": [
            {{"name": "主题名称", "description": "分析描述", "keywords": ["关键词1", "关键词2"]}}
        ],
        "insights": ["洞察1", "洞察2", "洞察3"],
        "opportunities": ["机会1", "机会2"]
    }}
    """
    
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.7
        )
        result = response.choices[0].message.content
        try:
            return json.loads(result)
        except:
            return generate_mock_analysis(data)
    except Exception as e:
        print(f"LLM API error: {e}")
        return generate_mock_analysis(data)

def generate_mock_analysis(data):
    return {
        "themes": [
            {
                "name": "AI 概念热潮",
                "description": "AI相关命名占据主导，反映市场对人工智能叙事的强烈兴趣",
                "keywords": ["ai", "gd01", "dna"]
            },
            {
                "name": "币安生态",
                "description": "币安相关命名持续热门，BNB Chain生态繁荣",
                "keywords": ["币安", "binance", "binancian"]
            },
            {
                "name": "社会事件驱动",
                "description": "世界杯、中美关系等社会事件成为热门命名来源",
                "keywords": ["世界杯", "中美", "川建国"]
            },
            {
                "name": "文化IP",
                "description": "动漫、游戏等文化IP衍生命名增多",
                "keywords": ["熊猫", "丧尸", "香蕉狗"]
            }
        ],
        "insights": [
            "AI概念代币近期表现强劲，值得关注",
            "币安生态相关代币流动性较好",
            "社会热点事件驱动的Meme币波动较大"
        ],
        "opportunities": [
            "关注AI相关新币的早期布局机会",
            "留意世界杯期间相关主题代币"
        ]
    }

def generate_page(data, llm_analysis):
    html_template = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>MemeCloud · 土狗取名灵感平台</title>
<script src="https://cdn.jsdelivr.net/npm/echarts@5/dist/echarts.min.js"></script>
<script src="https://cdn.jsdelivr.net/npm/wordcloud@1.2.2/src/wordcloud2.js"></script>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Noto+Sans+SC:wght@300;400;500;700;900&display=swap" rel="stylesheet">
<style>
*,*::before,*::after{box-sizing:border-box;margin:0;padding:0}
:root{
  --bg:#0a0b0f;--bg2:#12141c;--bg3:#1a1d2b;--bg4:#222638;
  --text:#e8eaf0;--text2:#9ba0b4;--text3:#6b7087;
  --accent:#f0b90b;--accent2:#ff6b35;--accent3:#00d4aa;--accent4:#7c5cfc;--accent5:#ff4e8e;
  --border:#2a2e42;--glow:rgba(240,185,11,0.15);
  --radius:12px;--radius-lg:20px;
}
html{scroll-behavior:smooth}
body{font-family:'Inter','Noto Sans SC',system-ui,sans-serif;background:var(--bg);color:var(--text);overflow-x:hidden;line-height:1.6}
.header{position:sticky;top:0;z-index:100;background:rgba(10,11,15,0.85);backdrop-filter:blur(20px) saturate(1.8);border-bottom:1px solid var(--border);padding:0 2rem}
.header-inner{max-width:1400px;margin:0 auto;display:flex;align-items:center;justify-content:space-between;height:64px}
.logo{display:flex;align-items:center;gap:10px;text-decoration:none;color:var(--text)}
.logo-icon{width:36px;height:36px;background:linear-gradient(135deg,var(--accent),var(--accent2));border-radius:10px;display:flex;align-items:center;justify-content:center;font-size:20px}
.logo-text{font-weight:800;font-size:1.15rem;letter-spacing:-0.5px}
.logo-tag{font-size:0.65rem;color:var(--accent);background:rgba(240,185,11,0.12);padding:2px 8px;border-radius:20px;font-weight:600;letter-spacing:0.5px}
.nav{display:flex;gap:6px}
.nav a{color:var(--text2);text-decoration:none;font-size:0.82rem;font-weight:500;padding:6px 14px;border-radius:8px;transition:all .2s}
.nav a:hover,.nav a.active{color:var(--accent);background:var(--glow)}
.hero{padding:4rem 2rem 2rem;text-align:center;position:relative;overflow:hidden}
.hero::before{content:'';position:absolute;top:-200px;left:50%;transform:translateX(-50%);width:800px;height:800px;background:radial-gradient(circle,rgba(240,185,11,0.06) 0%,transparent 70%);pointer-events:none}
.hero h1{font-size:clamp(2rem,5vw,3.5rem);font-weight:900;letter-spacing:-1.5px;margin-bottom:0.5rem;background:linear-gradient(135deg,#fff 30%,var(--accent) 100%);-webkit-background-clip:text;-webkit-text-fill-color:transparent}
.hero p{color:var(--text2);font-size:1rem;max-width:600px;margin:0 auto 1.5rem}
.stats-bar{display:flex;justify-content:center;gap:2rem;flex-wrap:wrap;margin-bottom:2rem}
.stat-item{text-align:center}
.stat-val{font-size:1.8rem;font-weight:800;color:var(--accent)}
.stat-label{font-size:0.75rem;color:var(--text3);text-transform:uppercase;letter-spacing:1px;margin-top:2px}
.section{max-width:1400px;margin:0 auto;padding:2rem}
.section-title{font-size:1.5rem;font-weight:800;margin-bottom:1.5rem;display:flex;align-items:center;gap:10px}
.section-title .dot{width:8px;height:8px;border-radius:50%;background:var(--accent)}
.section-subtitle{color:var(--text2);font-size:0.85rem;margin-bottom:1.5rem}
.cloud-panel{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius-lg);overflow:hidden;position:relative}
.cloud-container{width:100%;height:500px;position:relative}
#wordCloudCanvas{width:100%;height:100%}
.cloud-controls{display:flex;gap:8px;padding:1rem;border-top:1px solid var(--border);flex-wrap:wrap}
.cloud-btn{background:var(--bg3);border:1px solid var(--border);color:var(--text2);padding:6px 16px;border-radius:8px;cursor:pointer;font-size:0.8rem;font-weight:500;transition:all .2s}
.cloud-btn:hover,.cloud-btn.active{background:var(--accent);color:#000;border-color:var(--accent)}
.grid-2{display:grid;grid-template-columns:1fr 1fr;gap:1.5rem}
.grid-3{display:grid;grid-template-columns:1fr 1fr 1fr;gap:1.5rem}
@media(max-width:1024px){.grid-2,.grid-3{grid-template-columns:1fr}}
.card{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius-lg);overflow:hidden;transition:transform .2s,border-color .2s}
.card:hover{border-color:var(--accent);transform:translateY(-2px)}
.card-header{padding:1rem 1.25rem;border-bottom:1px solid var(--border);display:flex;align-items:center;justify-content:space-between}
.card-title{font-weight:700;font-size:0.95rem}
.card-badge{font-size:0.65rem;padding:3px 10px;border-radius:20px;font-weight:600}
.card-body{padding:1.25rem}
.trending-list{list-style:none}
.trending-item{display:flex;align-items:center;gap:12px;padding:10px 0;border-bottom:1px solid rgba(42,46,66,0.5);cursor:pointer;transition:all .2s}
.trending-item:hover{padding-left:8px}
.trending-item:last-child{border-bottom:none}
.trending-rank{width:28px;height:28px;border-radius:8px;display:flex;align-items:center;justify-content:center;font-size:0.75rem;font-weight:800;flex-shrink:0}
.trending-rank.top1{background:linear-gradient(135deg,#ff6b35,#ff4e8e);color:#fff}
.trending-rank.top2{background:linear-gradient(135deg,var(--accent),#e6a800);color:#000}
.trending-rank.top3{background:linear-gradient(135deg,var(--accent3),#00b894);color:#000}
.trending-rank.normal{background:var(--bg3);color:var(--text2)}
.trending-name{font-weight:600;font-size:0.9rem;flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.trending-count{color:var(--accent);font-weight:700;font-size:0.85rem}
.trending-bar{height:3px;background:var(--bg3);border-radius:2px;flex:0 0 60px}
.trending-bar-fill{height:100%;border-radius:2px;background:linear-gradient(90deg,var(--accent),var(--accent2))}
.timeline{position:relative;padding-left:2rem}
.timeline::before{content:'';position:absolute;left:8px;top:0;bottom:0;width:2px;background:linear-gradient(180deg,var(--accent),var(--accent4),var(--accent3))}
.story-card{position:relative;margin-bottom:1.5rem;padding-left:1.5rem}
.story-card::before{content:'';position:absolute;left:-2rem;top:12px;width:14px;height:14px;border-radius:50%;background:var(--accent);border:3px solid var(--bg);z-index:1;box-shadow:0 0 12px rgba(240,185,11,0.4)}
.story-inner{background:var(--bg2);border:1px solid var(--border);border-radius:var(--radius);padding:1.25rem;transition:all .2s}
.story-inner:hover{border-color:var(--accent);box-shadow:0 4px 20px rgba(240,185,11,0.1)}
.story-time{font-size:0.72rem;color:var(--text3);margin-bottom:6px;font-weight:500}
.story-title{font-weight:700;font-size:1.05rem;margin-bottom:6px}
.story-symbol{display:inline-block;background:rgba(240,185,11,0.12);color:var(--accent);padding:2px 10px;border-radius:6px;font-size:0.78rem;font-weight:700;margin-bottom:8px}
.story-desc{color:var(--text2);font-size:0.85rem;line-height:1.7}
.story-meta{display:flex;gap:1rem;margin-top:10px;flex-wrap:wrap}
.story-meta span{font-size:0.72rem;color:var(--text3)}
.story-meta .hot{color:var(--accent2)}
.chart-box{width:100%;height:350px}
#bubbleChart{width:100%;height:450px}
.cat-grid{display:flex;flex-wrap:wrap;gap:8px}
.cat-pill{display:flex;align-items:center;gap:6px;background:var(--bg3);border:1px solid var(--border);border-radius:10px;padding:8px 14px;font-size:0.82rem;transition:all .2s;cursor:default}
.cat-pill:hover{border-color:var(--accent);transform:scale(1.03)}
.cat-pill .cat-dot{width:8px;height:8px;border-radius:50%;flex-shrink:0}
.cat-pill .cat-name{font-weight:600}
.cat-pill .cat-count{color:var(--text3);font-size:0.72rem}
#heatmapChart{width:100%;height:300px}
.footer{text-align:center;padding:3rem 2rem;color:var(--text3);font-size:0.78rem;border-top:1px solid var(--border);margin-top:3rem}
.footer a{color:var(--accent);text-decoration:none}
@keyframes fadeUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
.fade-up{animation:fadeUp .6s ease-out forwards}
.delay-1{animation-delay:.1s}
.delay-2{animation-delay:.2s}
.delay-3{animation-delay:.3s}
::-webkit-scrollbar{width:6px}
::-webkit-scrollbar-track{background:var(--bg)}
::-webkit-scrollbar-thumb{background:var(--bg4);border-radius:3px}
::-webkit-scrollbar-thumb:hover{background:var(--text3)}
@media(max-width:768px){
  .hero h1{font-size:1.8rem}
  .stats-bar{gap:1rem}
  .stat-val{font-size:1.3rem}
  .cloud-container{height:350px}
  .header{padding:0 1rem}
  .section{padding:1.5rem 1rem}
  .nav{display:none}
}
.theme-card{background:linear-gradient(135deg,var(--bg2),var(--bg3));border:1px solid var(--border);border-radius:var(--radius);padding:1.25rem;transition:all .2s}
.theme-card:hover{border-color:var(--accent);box-shadow:0 4px 20px rgba(240,185,11,0.1)}
.theme-name{font-weight:700;font-size:1rem;color:var(--accent);margin-bottom:6px}
.theme-desc{color:var(--text2);font-size:0.82rem;margin-bottom:10px}
.theme-keywords{display:flex;flex-wrap:wrap;gap:4px}
.theme-keyword{background:rgba(240,185,11,0.12);color:var(--accent);padding:3px 10px;border-radius:12px;font-size:0.68rem}
.insight-item{display:flex;align-items:flex-start;gap:10px;padding:10px 0;border-bottom:1px solid rgba(42,46,66,0.3)}
.insight-item:last-child{border-bottom:none}
.insight-icon{width:20px;height:20px;border-radius:50%;background:var(--accent);display:flex;align-items:center;justify-content:center;font-size:10px;color:#000;font-weight:bold;flex-shrink:0}
.insight-text{color:var(--text2);font-size:0.85rem}
</style>
</head>
<body>
<header class="header">
  <div class="header-inner">
    <a href="#" class="logo">
      <div class="logo-icon">M</div>
      <span class="logo-text">MemeCloud</span>
      <span class="logo-tag">BETA</span>
    </a>
    <nav class="nav">
      <a href="#cloud" class="active">词云</a>
      <a href="#trending">热榜</a>
      <a href="#themes">AI分析</a>
      <a href="#stories">故事</a>
      <a href="#analysis">分析</a>
    </nav>
  </div>
</header>
<section class="hero">
  <h1 class="fade-up">发现下一个爆款 Meme</h1>
  <p class="fade-up delay-1">实时分析链上土狗币命名趋势，从 {token_count} 个新币中提炼灵感，捕捉下一个 GD01 级别的叙事</p>
  <div class="stats-bar fade-up delay-2">
    <div class="stat-item"><div class="stat-val" id="statTokens">{token_count}</div><div class="stat-label">48h 新币</div></div>
    <div class="stat-item"><div class="stat-val" id="statNames">{name_count}</div><div class="stat-label">命名数据</div></div>
    <div class="stat-item"><div class="stat-val" id="statTrends">{trend_count}</div><div class="stat-label">热门叙事</div></div>
    <div class="stat-item"><div class="stat-val" id="statUpdated">--</div><div class="stat-label">最近更新</div></div>
  </div>
</section>
<section class="section" id="cloud">
  <div class="section-title"><span class="dot"></span>命名词云</div>
  <p class="section-subtitle">词越大代表出现频次越高 · 点击词汇查看详情 · 可切换不同维度</p>
  <div class="cloud-panel">
    <div class="cloud-container">
      <canvas id="wordCloudCanvas"></canvas>
    </div>
    <div class="cloud-controls">
      <button class="cloud-btn active" data-filter="all">全部</button>
      <button class="cloud-btn" data-filter="cn">中文</button>
      <button class="cloud-btn" data-filter="en">English</button>
      <button class="cloud-btn" data-filter="hot">热门事件</button>
      <button class="cloud-btn" data-filter="crypto">币圈梗</button>
      <button class="cloud-btn" data-filter="culture">文化IP</button>
    </div>
  </div>
</section>
<section class="section" id="trending">
  <div class="grid-2">
    <div class="card">
      <div class="card-header">
        <span class="card-title">热门命名 TOP 20</span>
        <span class="card-badge" style="background:rgba(240,185,11,0.12);color:var(--accent)">按出现频次</span>
      </div>
      <div class="card-body">
        <ul class="trending-list" id="trendingList"></ul>
      </div>
    </div>
    <div class="card">
      <div class="card-header">
        <span class="card-title">命名热度气泡</span>
        <span class="card-badge" style="background:rgba(0,212,170,0.12);color:var(--accent3)">频次 × 持有人</span>
      </div>
      <div class="card-body">
        <div id="bubbleChart"></div>
      </div>
    </div>
  </div>
</section>
<section class="section" id="themes">
  <div class="section-title"><span class="dot" style="background:var(--accent4)"></span>AI 智能分析</div>
  <p class="section-subtitle">大模型实时分析当前热门叙事主题，捕捉市场情绪变化</p>
  <div class="grid-2">
    <div class="card">
      <div class="card-header"><span class="card-title">热门主题</span></div>
      <div class="card-body" id="themeCards"></div>
    </div>
    <div class="card">
      <div class="card-header"><span class="card-title">市场洞察</span></div>
      <div class="card-body" id="insightsList"></div>
    </div>
  </div>
</section>
<section class="section">
  <div class="section-title"><span class="dot" style="background:var(--accent4)"></span>叙事分类</div>
  <p class="section-subtitle">AI 自动将命名归类为不同叙事方向，帮助你发现热门赛道</p>
  <div class="grid-2">
    <div class="card">
      <div class="card-header"><span class="card-title">分类分布</span></div>
      <div class="card-body"><div id="categoryChart" class="chart-box"></div></div>
    </div>
    <div class="card">
      <div class="card-header"><span class="card-title">热门标签</span></div>
      <div class="card-body"><div class="cat-grid" id="categoryPills"></div></div>
    </div>
  </div>
</section>
<section class="section" id="stories">
  <div class="section-title"><span class="dot" style="background:var(--accent2)"></span>背后的故事</div>
  <p class="section-subtitle">每个爆款土狗背后都有一个故事 · 从现实事件到链上 Meme 的叙事链条</p>
  <div class="timeline" id="timeline"></div>
</section>
<section class="section" id="analysis">
  <div class="section-title"><span class="dot" style="background:var(--accent3)"></span>发币时间热力图</div>
  <p class="section-subtitle">分析不同时段的发币活跃度，找到最佳发射窗口</p>
  <div class="card">
    <div class="card-body"><div id="heatmapChart"></div></div>
  </div>
</section>
<section class="section">
  <div class="section-title"><span class="dot" style="background:var(--accent5)"></span>命名关键词矩阵</div>
  <p class="section-subtitle">矩形树图展示关键词的整体占比分布</p>
  <div class="card">
    <div class="card-body"><div id="treemapChart" style="width:100%;height:400px"></div></div>
  </div>
</section>
<footer class="footer">
  <p>MemeCloud · 土狗取名灵感平台 · 数据来源于 BSC 链上实时扫描</p>
  <p style="margin-top:6px">数据来源: <a href="https://github.com/liuqinh2s/token_trader" target="_blank">token_trader</a> | 更新时间: {update_time}</p>
</footer>
<script>
const SITE_DATA = {data_json};
document.getElementById('statUpdated').textContent = new Date().toLocaleTimeString('zh-CN',{hour:'2-digit',minute:'2-digit'});
function renderWordCloud(filter) {
  const canvas = document.getElementById('wordCloudCanvas');
  const rect = canvas.parentElement.getBoundingClientRect();
  canvas.width = rect.width * 2;
  canvas.height = rect.height * 2;
  canvas.style.width = rect.width + 'px';
  canvas.style.height = rect.height + 'px';
  let data = SITE_DATA.wordcloud;
  const isChinese = (s) => /[\u4e00-\u9fff]/.test(s);
  if (filter === 'cn') data = data.filter(d => isChinese(d[0]));
  else if (filter === 'en') data = data.filter(d => !isChinese(d[0]));
  else if (filter === 'hot') data = data.filter(d => ['世界杯','川建国','中美','罗永浩','japanfund','美加墨世界杯','prosecutors','红领巾','大船','鲁比奥','卢比奥'].some(k => d[0].includes(k)));
  else if (filter === 'crypto') data = data.filter(d => ['币安','binance','dna','meme','nft','bnb','pancake','defi','token','perps','cake','usdt','tst'].some(k => d[0].toLowerCase().includes(k)));
  else if (filter === 'culture') data = data.filter(d => ['丧尸','清道夫','美少女','唐三藏','马嘉祺','书呆子','华子','来根','踏羊','踏马','香蕉狗','推背图','梭子蟹','熊猫','the boys','pepe'].some(k => d[0].toLowerCase().includes(k)));
  const colors = ['#f0b90b','#ff6b35','#00d4aa','#7c5cfc','#ff4e8e','#4ecdc4','#ff8a65','#ab47bc','#42a5f5','#66bb6a'];
  const maxVal = Math.max(...data.map(d => d[1]));
  WordCloud(canvas, {
    list: data.map(d => [d[0], d[1]]),
    gridSize: Math.round(8 * (rect.width / 800)),
    weightFactor: function(size) {
      return (size / maxVal) * (rect.width < 600 ? 40 : 70) + 10;
    },
    fontFamily: "'Noto Sans SC', 'Inter', sans-serif",
    fontWeight: 700,
    color: function() { return colors[Math.floor(Math.random() * colors.length)]; },
    rotateRatio: 0.3,
    rotationSteps: 3,
    backgroundColor: 'transparent',
    drawOutOfBound: false,
    shrinkToFit: true,
    click: function(item) {
      if (item) alert('「' + item[0] + '」出现 ' + item[1] + ' 次');
    }
  });
}
document.querySelectorAll('.cloud-btn').forEach(btn => {
  btn.addEventListener('click', function() {
    document.querySelectorAll('.cloud-btn').forEach(b => b.classList.remove('active'));
    this.classList.add('active');
    renderWordCloud(this.dataset.filter);
  });
});
setTimeout(() => renderWordCloud('all'), 300);
const trendingEl = document.getElementById('trendingList');
const maxCount = SITE_DATA.trending[0].count;
SITE_DATA.trending.forEach((item, i) => {
  const rankClass = i === 0 ? 'top1' : i === 1 ? 'top2' : i === 2 ? 'top3' : 'normal';
  const pct = (item.count / maxCount * 100).toFixed(0);
  trendingEl.innerHTML += `
    <li class="trending-item">
      <span class="trending-rank ${rankClass}">${i+1}</span>
      <span class="trending-name">${item.name}</span>
      <span class="trending-count">${item.count}x</span>
      <span class="trending-bar"><span class="trending-bar-fill" style="width:${pct}%"></span></span>
    </li>`;
});
const bubbleChart = echarts.init(document.getElementById('bubbleChart'));
const bubbleData = SITE_DATA.bubble.filter(d => d.holders > 0).map(d => ({
  name: d.name,
  value: [d.count, Math.log10(d.holders + 1), d.holders, d.count]
}));
bubbleChart.setOption({
  tooltip: {
    formatter: p => `<b>${p.data.name}</b><br/>出现 ${p.data.value[3]} 次<br/>最多 ${p.data.value[2]} holders`
  },
  xAxis: { name: '出现频次', nameTextStyle:{color:'#6b7087'}, axisLine:{lineStyle:{color:'#2a2e42'}}, axisLabel:{color:'#9ba0b4'}, splitLine:{lineStyle:{color:'#1a1d2b'}} },
  yAxis: { name: 'log(Holders)', nameTextStyle:{color:'#6b7087'}, axisLine:{lineStyle:{color:'#2a2e42'}}, axisLabel:{color:'#9ba0b4'}, splitLine:{lineStyle:{color:'#1a1d2b'}} },
  series: [{
    type: 'scatter',
    data: bubbleData,
    symbolSize: function(val) { return Math.max(8, Math.min(50, val[1] * 8)); },
    itemStyle: {
      color: function(p) {
        const colors = ['#f0b90b','#ff6b35','#00d4aa','#7c5cfc','#ff4e8e'];
        return colors[p.dataIndex % colors.length];
      },
      opacity: 0.75
    },
    label: {
      show: true,
      formatter: p => p.data.value[2] > 100 ? p.data.name : '',
      fontSize: 10,
      color: '#e8eaf0'
    }
  }]
});
const catChart = echarts.init(document.getElementById('categoryChart'));
const catColors = ['#f0b90b','#ff6b35','#00d4aa','#7c5cfc','#ff4e8e','#4ecdc4','#ff8a65','#ab47bc'];
const catData = Object.entries(SITE_DATA.categories).map(([name, val], i) => ({
  name, value: val, itemStyle: {color: catColors[i]}
}));
catChart.setOption({
  tooltip: { trigger: 'item', formatter: '{b}: {c} ({d}%)' },
  legend: { show: false },
  series: [{
    type: 'pie',
    radius: ['40%', '75%'],
    avoidLabelOverlap: true,
    itemStyle: { borderRadius: 6, borderColor: '#12141c', borderWidth: 2 },
    label: { color: '#9ba0b4', fontSize: 11 },
    labelLine: { lineStyle: { color: '#2a2e42' } },
    data: catData
  }]
});
const pillsEl = document.getElementById('categoryPills');
Object.entries(SITE_DATA.category_details).forEach(([cat, keywords], i) => {
  const color = catColors[i];
  keywords.slice(0, 5).forEach(kw => {
    const freq = SITE_DATA.freq.find(f => f.name.toLowerCase() === kw.toLowerCase());
    const count = freq ? freq.count : '?';
    pillsEl.innerHTML += `<div class="cat-pill"><span class="cat-dot" style="background:${color}"></span><span class="cat-name">${kw}</span><span class="cat-count">${count}x</span></div>`;
  });
});
const themeCardsEl = document.getElementById('themeCards');
SITE_DATA.themes.forEach(theme => {
  themeCardsEl.innerHTML += `
    <div class="theme-card">
      <div class="theme-name">${theme.name}</div>
      <div class="theme-desc">${theme.description}</div>
      <div class="theme-keywords">${theme.keywords.map(k => `<span class="theme-keyword">${k}</span>`).join('')}</div>
    </div>`;
});
const insightsEl = document.getElementById('insightsList');
SITE_DATA.insights.forEach((insight, i) => {
  insightsEl.innerHTML += `
    <div class="insight-item">
      <span class="insight-icon">${i+1}</span>
      <span class="insight-text">${insight}</span>
    </div>`;
});
const timelineEl = document.getElementById('timeline');
const tagColors = {hot:'#ff6b35',culture:'#7c5cfc',event:'#00d4aa',politics:'#ff4e8e',celeb:'#f0b90b',ai:'#42a5f5'};
const tagLabels = {hot:'热门',culture:'文化',event:'事件',politics:'政治',celeb:'名人',ai:'AI'};
SITE_DATA.stories.forEach(s => {
  const tagColor = tagColors[s.tag] || '#f0b90b';
  const tagLabel = tagLabels[s.tag] || s.tag;
  timelineEl.innerHTML += `
    <div class="story-card">
      <div class="story-inner">
        <div class="story-time">${s.time}</div>
        <div class="story-title">${s.title}</div>
        <span class="story-symbol">$${s.symbol}</span>
        <div class="story-desc">${s.desc}</div>
        <div class="story-meta">
          <span style="color:${tagColor}">#${tagLabel}</span>
          <span class="hot">出现 ${s.freq} 次</span>
          ${s.holders > 0 ? `<span>最多 ${s.holders.toLocaleString()} holders</span>` : ''}
        </div>
      </div>
    </div>`;
});
const heatmapChart = echarts.init(document.getElementById('heatmapChart'));
const hours = Array.from({length:24}, (_, i) => i + ':00');
const days = ['周一','周二','周三','周四','周五','周六','周日'];
heatmapChart.setOption({
  tooltip: { formatter: p => `${days[p.value[1]]} ${hours[p.value[0]]}<br/>发币数: ${p.value[2]}` },
  grid: { left: 60, right: 20, top: 10, bottom: 40 },
  xAxis: { type: 'category', data: hours, axisLine:{lineStyle:{color:'#2a2e42'}}, axisLabel:{color:'#6b7087',fontSize:10} },
  yAxis: { type: 'category', data: days, axisLine:{lineStyle:{color:'#2a2e42'}}, axisLabel:{color:'#9ba0b4'} },
  visualMap: { min: 0, max: 65, calculable: false, orient: 'horizontal', left: 'center', bottom: 0, show: false,
    inRange: { color: ['#12141c','#1a3a2a','#2d6b4a','#00d4aa','#f0b90b','#ff6b35'] }
  },
  series: [{
    type: 'heatmap',
    data: SITE_DATA.heatmap,
    label: { show: false },
    itemStyle: { borderRadius: 3, borderColor: '#0a0b0f', borderWidth: 1 }
  }]
});
const treemapChart = echarts.init(document.getElementById('treemapChart'));
const treemapData = SITE_DATA.wordcloud.slice(0, 60).map((d, i) => ({
  name: d[0],
  value: d[1],
  itemStyle: {
    color: catColors[i % catColors.length],
    borderColor: '#0a0b0f',
    borderWidth: 1
  }
}));
treemapChart.setOption({
  tooltip: { formatter: p => `<b>${p.name}</b><br/>出现 ${p.value} 次` },
  series: [{
    type: 'treemap',
    data: treemapData,
    roam: false,
    nodeClick: false,
    breadcrumb: { show: false },
    label: { fontSize: 12, color: '#fff', fontWeight: 600 },
    upperLabel: { show: false },
    itemStyle: { borderRadius: 4 },
    levels: [{
      itemStyle: { borderColor: '#0a0b0f', borderWidth: 2, gapWidth: 2 }
    }]
  }]
});
window.addEventListener('resize', () => {
  bubbleChart.resize();
  catChart.resize();
  heatmapChart.resize();
  treemapChart.resize();
  renderWordCloud(document.querySelector('.cloud-btn.active')?.dataset.filter || 'all');
});
document.querySelectorAll('.nav a').forEach(a => {
  a.addEventListener('click', function(e) {
    e.preventDefault();
    document.querySelectorAll('.nav a').forEach(n => n.classList.remove('active'));
    this.classList.add('active');
    const target = document.querySelector(this.getAttribute('href'));
    if (target) target.scrollIntoView({ behavior: 'smooth', block: 'start' });
  });
});
</script>
</body>
</html>"""
    
    data_json = data.copy()
    data_json['themes'] = llm_analysis['themes']
    data_json['insights'] = llm_analysis['insights']
    
    token_count = len(data.get('wordcloud', []))
    name_count = sum(d[1] for d in data.get('wordcloud', []))
    trend_count = len(data.get('categories', {}))
    update_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    
    html = html_template.replace('{token_count}', str(token_count))
    html = html.replace('{name_count}', f'{name_count:,}')
    html = html.replace('{trend_count}', str(trend_count))
    html = html.replace('{update_time}', update_time)
    html = html.replace('{data_json}', json.dumps(data_json, ensure_ascii=False))
    
    return html

def main():
    print("Loading data...")
    try:
        with open('data.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
    except:
        print("No data.json found, using fallback")
        data = {
            "wordcloud": [["币安人", 85], ["gd01", 76], ["chinese take over", 73], ["世界杯", 65], ["川建国", 65], ["dna", 67], ["冲鸭", 49], ["能力", 58], ["中美", 40], ["ai", 37]],
            "trending": [{"name": "币安人", "count": 85}, {"name": "gd01", "count": 76}, {"name": "chinese take over", "count": 73}, {"name": "世界杯", "count": 65}, {"name": "川建国", "count": 65}],
            "bubble": [{"name": "币安人", "count": 85, "holders": 1250}, {"name": "gd01", "count": 76, "holders": 2340}, {"name": "dna", "count": 67, "holders": 890}],
            "categories": {"热门事件": 25, "币圈梗": 18, "文化IP": 15, "AI相关": 12, "政治人物": 10},
            "category_details": {"热门事件": ["世界杯", "中美", "川建国"], "币圈梗": ["币安", "meme", "dna"], "文化IP": ["熊猫", "香蕉狗", "丧尸"]},
            "freq": [{"name": "币安人", "count": 85}, {"name": "gd01", "count": 76}],
            "stories": [{"time": "2小时前", "title": "GD01 引爆市场", "symbol": "GD01", "desc": "国产AI概念币GD01横空出世，24小时涨幅超过1000%", "tag": "ai", "freq": 76, "holders": 2340}],
            "heatmap": [[0, 0, 15], [1, 0, 23], [2, 0, 18], [3, 0, 8], [4, 0, 5], [5, 0, 12], [6, 0, 35], [7, 0, 45], [8, 0, 52], [9, 0, 48], [10, 0, 38], [11, 0, 25], [12, 0, 32], [13, 0, 41], [14, 0, 36], [15, 0, 28], [16, 0, 22], [17, 0, 30], [18, 0, 45], [19, 0, 58], [20, 0, 62], [21, 0, 55], [22, 0, 40], [23, 0, 25], [0, 1, 18], [1, 1, 28], [2, 1, 15], [3, 1, 10], [4, 1, 6], [5, 1, 15], [6, 1, 42], [7, 1, 50], [8, 1, 58], [9, 1, 52], [10, 1, 45], [11, 1, 30], [12, 1, 38], [13, 1, 48], [14, 1, 42], [15, 1, 32], [16, 1, 25], [17, 1, 35], [18, 1, 52], [19, 1, 65], [20, 1, 68], [21, 1, 58], [22, 1, 45], [23, 1, 28], [0, 2, 12], [1, 2, 20], [2, 2, 12], [3, 2, 8], [4, 2, 5], [5, 2, 10], [6, 2, 35], [7, 2, 42], [8, 2, 48], [9, 2, 45], [10, 2, 38], [11, 2, 28], [12, 2, 35], [13, 2, 42], [14, 2, 38], [15, 2, 30], [16, 2, 22], [17, 2, 30], [18, 2, 48], [19, 2, 62], [20, 2, 65], [21, 2, 55], [22, 2, 42], [23, 2, 25], [0, 3, 10], [1, 3, 18], [2, 3, 10], [3, 3, 6], [4, 3, 4], [5, 3, 8], [6, 3, 30], [7, 3, 38], [8, 3, 45], [9, 3, 42], [10, 3, 35], [11, 3, 25], [12, 3, 32], [13, 3, 40], [14, 3, 35], [15, 3, 28], [16, 3, 20], [17, 3, 28], [18, 3, 45], [19, 3, 58], [20, 3, 62], [21, 3, 52], [22, 3, 40], [23, 3, 22], [0, 4, 8], [1, 4, 15], [2, 4, 8], [3, 4, 5], [4, 4, 3], [5, 4, 6], [6, 4, 25], [7, 4, 35], [8, 4, 42], [9, 4, 38], [10, 4, 32], [11, 4, 22], [12, 4, 28], [13, 4, 35], [14, 4, 30], [15, 4, 25], [16, 4, 18], [17, 4, 25], [18, 4, 42], [19, 4, 55], [20, 4, 60], [21, 4, 50], [22, 4, 38], [23, 4, 20], [0, 5, 15], [1, 5, 25], [2, 5, 18], [3, 5, 12], [4, 5, 8], [5, 5, 15], [6, 5, 40], [7, 5, 55], [8, 5, 65], [9, 5, 58], [10, 5, 45], [11, 5, 35], [12, 5, 42], [13, 5, 50], [14, 5, 45], [15, 5, 38], [16, 5, 32], [17, 5, 40], [18, 5, 58], [19, 5, 70], [20, 5, 72], [21, 5, 62], [22, 5, 48], [23, 5, 30], [0, 6, 18], [1, 6, 30], [2, 6, 22], [3, 6, 15], [4, 6, 10], [5, 6, 18], [6, 6, 45], [7, 6, 60], [8, 6, 70], [9, 6, 62], [10, 6, 50], [11, 6, 38], [12, 6, 45], [13, 6, 55], [14, 6, 48], [15, 6, 40], [16, 6, 35], [17, 6, 45], [18, 6, 62], [19, 6, 75], [20, 6, 78], [21, 6, 68], [22, 6, 52], [23, 6, 35]]
        }
    
    print("Analyzing data with LLM...")
    llm_analysis = analyze_with_llm(data)
    
    print("Generating page...")
    html = generate_page(data, llm_analysis)
    
    with open('index.html', 'w', encoding='utf-8') as f:
        f.write(html)
    
    print("✓ Page generated successfully")

if __name__ == "__main__":
    main()