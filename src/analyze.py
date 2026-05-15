"""
analyze.py — Use DeepSeek LLM to analyze token naming trends.

Reads data/raw_tokens.json, calls DeepSeek API to:
1. Extract and weight keywords for word cloud
2. Categorize tokens into narrative themes
3. Generate story summaries for top narratives

Outputs data/analyzed.json
"""

import json
import os
import sys
from datetime import datetime, timezone

from openai import OpenAI

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")


def get_client():
    api_key = os.environ.get("DEEPSEEK_API_KEY", "")
    if not api_key:
        print("[ANALYZE] WARNING: DEEPSEEK_API_KEY not set, using rule-based fallback")
        return None
    return OpenAI(api_key=api_key, base_url="https://api.deepseek.com")


def call_llm(client, system_prompt, user_prompt, max_tokens=4000):
    """Call DeepSeek API and return response text."""
    if client is None:
        return None
    try:
        response = client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            max_tokens=max_tokens,
            temperature=0.3,
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"[ANALYZE] LLM error: {e}")
        return None


def analyze_categories(client, freq_list, token_list):
    """Use LLM to categorize token names into narrative themes."""
    # Prepare top names for LLM
    top_names = [f"{item['name']} ({item['count']}次)" for item in freq_list[:80]]
    top_tokens_desc = []
    for t in token_list[:50]:
        desc = t.get("descr", "")
        line = f"name={t['name']}, symbol={t['symbol']}, holders={t['holders']}"
        if desc:
            line += f", desc={desc[:80]}"
        top_tokens_desc.append(line)

    system_prompt = """你是一个加密货币 Meme 文化分析师。你需要分析近48小时链上新发行的土狗币命名趋势。
请用 JSON 格式返回分析结果。"""

    user_prompt = f"""以下是近48小时BSC链上新发行的土狗币命名频次排行（出现次数越多说明越多人在蹭这个热点）：

{chr(10).join(top_names)}

以下是按持有人数排行的热门代币详情：
{chr(10).join(top_tokens_desc)}

请分析这些命名趋势，返回 JSON 格式：
{{
  "categories": [
    {{
      "name": "分类名称（如：科技/AI、热点事件、币安生态等）",
      "color": "十六进制颜色代码",
      "keywords": ["属于此分类的关键词列表，从上面的命名中选取"],
      "description": "一句话描述这个分类的热度来源"
    }}
  ],
  "stories": [
    {{
      "title": "事件标题",
      "symbol": "最相关的代币symbol",
      "desc": "100字以内描述这个事件的来龙去脉，以及为什么会成为土狗币命名热点",
      "keywords": ["相关的关键词"],
      "tag": "hot/culture/event/politics/celeb/ai/crypto 之一",
      "freq": 出现频次数字,
      "holders": 最大持有人数
    }}
  ],
  "wordcloud_boost": [
    {{
      "word": "应该在词云中突出显示的关键词",
      "weight": 1.0到3.0的权重倍数,
      "reason": "为什么这个词值得关注"
    }}
  ],
  "summary": "用2-3句话总结当前的土狗命名趋势，指出最值得关注的方向"
}}

要求：
- categories 至少 6 个分类
- stories 至少 6 个故事，选择最有叙事价值的热点
- 故事描述要具体、有信息量，要解释为什么这个名字会火
- wordcloud_boost 选出 10-15 个最值得关注的词"""

    result = call_llm(client, system_prompt, user_prompt, max_tokens=4000)
    if result:
        try:
            return json.loads(result)
        except json.JSONDecodeError:
            print(f"[ANALYZE] Failed to parse LLM response as JSON")
            print(f"[ANALYZE] Response: {result[:500]}")
    return None


def rule_based_fallback(freq_list, token_list):
    """Fallback analysis without LLM."""
    # Simple keyword-based categorization
    category_rules = {
        "币安生态": {
            "color": "#f0b90b",
            "keywords_match": ["币安", "binance", "bnb", "binancian"],
            "description": "币安平台相关话题和社区文化",
        },
        "科技/AI": {
            "color": "#42a5f5",
            "keywords_match": ["ai", "机器人", "科技", "宇树", "gd01", "xbubble", "丧尸清道夫", "minimax"],
            "description": "科技创新和AI技术相关热点",
        },
        "热点事件": {
            "color": "#00d4aa",
            "keywords_match": ["世界杯", "worldcup", "川建国", "川普", "trump", "中美", "罗永浩", "japan"],
            "description": "时事新闻和社会热点事件",
        },
        "文化/梗": {
            "color": "#7c5cfc",
            "keywords_match": ["来根华子", "冲鸭", "我特马来了", "踏羊", "书呆子", "唐三藏", "美少女"],
            "description": "中文互联网梗和文化IP",
        },
        "Meme动物": {
            "color": "#ff4e8e",
            "keywords_match": ["狗", "猫", "蟹", "蜂蜜", "熊猫", "鹅", "bape"],
            "description": "动物主题Meme代币",
        },
        "社区/共识": {
            "color": "#ff6b35",
            "keywords_match": ["共建", "build", "cto", "chinese take over", "共赢", "共识"],
            "description": "社区共识和运动型命名",
        },
        "金融/交易": {
            "color": "#4ecdc4",
            "keywords_match": ["dna", "nft", "token", "perps", "swap", "fund"],
            "description": "金融概念和交易工具相关",
        },
        "情绪/口号": {
            "color": "#ab47bc",
            "keywords_match": ["牛回", "沾沾好运", "阳光", "心怀", "higher", "freedom"],
            "description": "情绪表达和口号型命名",
        },
    }

    categories = []
    for cat_name, rule in category_rules.items():
        matched_keywords = []
        for item in freq_list[:200]:
            name_lower = item["name"].lower()
            for kw in rule["keywords_match"]:
                if kw.lower() in name_lower:
                    matched_keywords.append(item["name"])
                    break
        categories.append({
            "name": cat_name,
            "color": rule["color"],
            "keywords": matched_keywords[:15],
            "description": rule["description"],
        })

    # Generate basic stories from top frequency items
    stories = []
    seen_names = set()
    for item in freq_list[:30]:
        name = item["name"]
        if name in seen_names or len(name) < 2:
            continue
        # Find matching token for holders
        holders = 0
        symbol = name
        descr = ""
        for t in token_list:
            if t["name"].lower() == name or t["symbol"].lower() == name:
                holders = max(holders, t["holders"])
                symbol = t["symbol"] or name
                descr = t.get("descr", "")
                break

        stories.append({
            "title": name,
            "symbol": symbol,
            "desc": descr[:150] if descr else f"「{name}」在48小时内出现{item['count']}次，是当前链上热门命名之一。",
            "keywords": [name],
            "tag": "hot",
            "freq": item["count"],
            "holders": holders,
        })
        seen_names.add(name)
        if len(stories) >= 10:
            break

    return {
        "categories": categories,
        "stories": stories,
        "wordcloud_boost": [],
        "summary": f"近48小时共出现{len(freq_list)}个重复命名，最热门的是「{freq_list[0]['name']}」（{freq_list[0]['count']}次）。",
    }


def build_wordcloud_data(freq_list, llm_result):
    """Build final word cloud data with LLM-boosted weights."""
    boost_map = {}
    if llm_result and "wordcloud_boost" in llm_result:
        for item in llm_result["wordcloud_boost"]:
            boost_map[item["word"].lower()] = item.get("weight", 1.5)

    wordcloud = []
    for item in freq_list[:200]:
        name = item["name"]
        count = item["count"]
        if len(name) < 2:
            continue
        boost = boost_map.get(name.lower(), 1.0)
        wordcloud.append([name, round(count * boost)])

    wordcloud.sort(key=lambda x: x[1], reverse=True)
    return wordcloud


def build_heatmap_data(token_list):
    """Build heatmap from token creation times."""
    heatmap = {}
    for t in token_list:
        created = t.get("createdAt", 0)
        if not created:
            continue
        dt = datetime.fromtimestamp(created / 1000, tz=timezone.utc)
        day = dt.weekday()  # 0=Mon
        hour = dt.hour
        key = (hour, day)
        heatmap[key] = heatmap.get(key, 0) + 1

    result = []
    for day in range(7):
        for hour in range(24):
            val = heatmap.get((hour, day), 0)
            result.append([hour, day, val])
    return result


def build_bubble_data(freq_list, token_list):
    """Build bubble chart data: frequency vs holders."""
    bubble = []
    for item in freq_list[:50]:
        name = item["name"]
        count = item["count"]
        holders = 0
        for t in token_list:
            if t["name"].lower() == name or t["symbol"].lower() == name:
                holders = max(holders, t["holders"])
        bubble.append({"name": name, "count": count, "holders": holders})
    return bubble


def main():
    raw_path = os.path.join(DATA_DIR, "raw_tokens.json")
    if not os.path.exists(raw_path):
        print(f"[ANALYZE] ERROR: {raw_path} not found. Run fetch_data.py first.")
        sys.exit(1)

    with open(raw_path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    freq_list = raw["frequencies"]
    token_list = raw["tokens"]

    print(f"[ANALYZE] Input: {len(freq_list)} frequencies, {len(token_list)} tokens")

    # Try LLM analysis
    client = get_client()
    llm_result = analyze_categories(client, freq_list, token_list)

    if llm_result:
        print("[ANALYZE] LLM analysis successful")
    else:
        print("[ANALYZE] Using rule-based fallback")
        llm_result = rule_based_fallback(freq_list, token_list)

    # Build all visualization data
    wordcloud = build_wordcloud_data(freq_list, llm_result)
    heatmap = build_heatmap_data(token_list)
    bubble = build_bubble_data(freq_list, token_list)

    # Build category counts
    cat_counts = {}
    cat_details = {}
    for cat in llm_result.get("categories", []):
        cat_name = cat["name"]
        keywords = cat.get("keywords", [])
        total = 0
        for kw in keywords:
            for item in freq_list:
                if item["name"].lower() == kw.lower():
                    total += item["count"]
                    break
        cat_counts[cat_name] = total
        cat_details[cat_name] = {
            "keywords": keywords,
            "color": cat.get("color", "#f0b90b"),
            "description": cat.get("description", ""),
        }

    # Trending list (top 20)
    trending = freq_list[:20]

    output = {
        "buildTime": datetime.now(timezone.utc).isoformat(),
        "totalTokens": raw["totalTokens"],
        "totalNames": raw["totalNames"],
        "wordcloud": wordcloud,
        "trending": trending,
        "categories": cat_counts,
        "category_details": cat_details,
        "stories": llm_result.get("stories", []),
        "heatmap": heatmap,
        "bubble": bubble,
        "summary": llm_result.get("summary", ""),
        "freq": freq_list[:100],
    }

    out_path = os.path.join(DATA_DIR, "analyzed.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=1)

    print(f"[ANALYZE] Output -> {out_path}")
    print(f"[ANALYZE] Summary: {llm_result.get('summary', 'N/A')}")


if __name__ == "__main__":
    main()
