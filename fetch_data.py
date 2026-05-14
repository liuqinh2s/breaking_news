import requests
import json
import os

def fetch_from_github(repo, branch, path):
    url = f"https://raw.githubusercontent.com/{repo}/{branch}/{path}"
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        return response.text
    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        return None

def main():
    print("Fetching data from token_trader...")
    
    data = {}
    
    wordcloud_data = fetch_from_github("liuqinh2s/token_trader", "data", "wordcloud.json")
    if wordcloud_data:
        try:
            data['wordcloud'] = json.loads(wordcloud_data)
            print(f"✓ wordcloud: {len(data['wordcloud'])} entries")
        except:
            print("Failed to parse wordcloud.json")
    
    trending_data = fetch_from_github("liuqinh2s/token_trader", "data", "trending.json")
    if trending_data:
        try:
            data['trending'] = json.loads(trending_data)
            print(f"✓ trending: {len(data['trending'])} entries")
        except:
            print("Failed to parse trending.json")
    
    bubble_data = fetch_from_github("liuqinh2s/token_trader", "data", "bubble.json")
    if bubble_data:
        try:
            data['bubble'] = json.loads(bubble_data)
            print(f"✓ bubble: {len(data['bubble'])} entries")
        except:
            print("Failed to parse bubble.json")
    
    categories_data = fetch_from_github("liuqinh2s/token_trader", "data", "categories.json")
    if categories_data:
        try:
            data['categories'] = json.loads(categories_data)
            print(f"✓ categories: {len(data['categories'])} entries")
        except:
            print("Failed to parse categories.json")
    
    category_details_data = fetch_from_github("liuqinh2s/token_trader", "data", "category_details.json")
    if category_details_data:
        try:
            data['category_details'] = json.loads(category_details_data)
            print(f"✓ category_details: {len(data['category_details'])} entries")
        except:
            print("Failed to parse category_details.json")
    
    freq_data = fetch_from_github("liuqinh2s/token_trader", "data", "freq.json")
    if freq_data:
        try:
            data['freq'] = json.loads(freq_data)
            print(f"✓ freq: {len(data['freq'])} entries")
        except:
            print("Failed to parse freq.json")
    
    stories_data = fetch_from_github("liuqinh2s/token_trader", "data", "stories.json")
    if stories_data:
        try:
            data['stories'] = json.loads(stories_data)
            print(f"✓ stories: {len(data['stories'])} entries")
        except:
            print("Failed to parse stories.json")
    
    heatmap_data = fetch_from_github("liuqinh2s/token_trader", "data", "heatmap.json")
    if heatmap_data:
        try:
            data['heatmap'] = json.loads(heatmap_data)
            print(f"✓ heatmap: {len(data['heatmap'])} entries")
        except:
            print("Failed to parse heatmap.json")
    
    if data:
        with open('data.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print("✓ Data saved to data.json")
    else:
        print("No data fetched, using fallback data")
        create_fallback_data()

def create_fallback_data():
    fallback = {
        "wordcloud": [["币安人", 85], ["gd01", 76], ["chinese take over", 73], ["世界杯", 65], ["川建国", 65], ["dna", 67], ["冲鸭", 49], ["能力", 58], ["中美", 40], ["ai", 37]],
        "trending": [{"name": "币安人", "count": 85}, {"name": "gd01", "count": 76}, {"name": "chinese take over", "count": 73}, {"name": "世界杯", "count": 65}, {"name": "川建国", "count": 65}],
        "bubble": [{"name": "币安人", "count": 85, "holders": 1250}, {"name": "gd01", "count": 76, "holders": 2340}, {"name": "dna", "count": 67, "holders": 890}],
        "categories": {"热门事件": 25, "币圈梗": 18, "文化IP": 15, "AI相关": 12, "政治人物": 10},
        "category_details": {"热门事件": ["世界杯", "中美", "川建国"], "币圈梗": ["币安", "meme", "dna"], "文化IP": ["熊猫", "香蕉狗", "丧尸"]},
        "freq": [{"name": "币安人", "count": 85}, {"name": "gd01", "count": 76}],
        "stories": [{"time": "2小时前", "title": "GD01 引爆市场", "symbol": "GD01", "desc": "国产AI概念币GD01横空出世，24小时涨幅超过1000%", "tag": "ai", "freq": 76, "holders": 2340}],
        "heatmap": [[0, 0, 15], [1, 0, 23], [2, 0, 18], [3, 0, 8], [4, 0, 5], [5, 0, 12], [6, 0, 35], [7, 0, 45], [8, 0, 52], [9, 0, 48], [10, 0, 38], [11, 0, 25], [12, 0, 32], [13, 0, 41], [14, 0, 36], [15, 0, 28], [16, 0, 22], [17, 0, 30], [18, 0, 45], [19, 0, 58], [20, 0, 62], [21, 0, 55], [22, 0, 40], [23, 0, 25], [0, 1, 18], [1, 1, 28], [2, 1, 15], [3, 1, 10], [4, 1, 6], [5, 1, 15], [6, 1, 42], [7, 1, 50], [8, 1, 58], [9, 1, 52], [10, 1, 45], [11, 1, 30], [12, 1, 38], [13, 1, 48], [14, 1, 42], [15, 1, 32], [16, 1, 25], [17, 1, 35], [18, 1, 52], [19, 1, 65], [20, 1, 68], [21, 1, 58], [22, 1, 45], [23, 1, 28], [0, 2, 12], [1, 2, 20], [2, 2, 12], [3, 2, 8], [4, 2, 5], [5, 2, 10], [6, 2, 35], [7, 2, 42], [8, 2, 48], [9, 2, 45], [10, 2, 38], [11, 2, 28], [12, 2, 35], [13, 2, 42], [14, 2, 38], [15, 2, 30], [16, 2, 22], [17, 2, 30], [18, 2, 48], [19, 2, 62], [20, 2, 65], [21, 2, 55], [22, 2, 42], [23, 2, 25], [0, 3, 10], [1, 3, 18], [2, 3, 10], [3, 3, 6], [4, 3, 4], [5, 3, 8], [6, 3, 30], [7, 3, 38], [8, 3, 45], [9, 3, 42], [10, 3, 35], [11, 3, 25], [12, 3, 32], [13, 3, 40], [14, 3, 35], [15, 3, 28], [16, 3, 20], [17, 3, 28], [18, 3, 45], [19, 3, 58], [20, 3, 62], [21, 3, 52], [22, 3, 40], [23, 3, 22], [0, 4, 8], [1, 4, 15], [2, 4, 8], [3, 4, 5], [4, 4, 3], [5, 4, 6], [6, 4, 25], [7, 4, 35], [8, 4, 42], [9, 4, 38], [10, 4, 32], [11, 4, 22], [12, 4, 28], [13, 4, 35], [14, 4, 30], [15, 4, 25], [16, 4, 18], [17, 4, 25], [18, 4, 42], [19, 4, 55], [20, 4, 60], [21, 4, 50], [22, 4, 38], [23, 4, 20], [0, 5, 15], [1, 5, 25], [2, 5, 18], [3, 5, 12], [4, 5, 8], [5, 5, 15], [6, 5, 40], [7, 5, 55], [8, 5, 65], [9, 5, 58], [10, 5, 45], [11, 5, 35], [12, 5, 42], [13, 5, 50], [14, 5, 45], [15, 5, 38], [16, 5, 32], [17, 5, 40], [18, 5, 58], [19, 5, 70], [20, 5, 72], [21, 5, 62], [22, 5, 48], [23, 5, 30], [0, 6, 18], [1, 6, 30], [2, 6, 22], [3, 6, 15], [4, 6, 10], [5, 6, 18], [6, 6, 45], [7, 6, 60], [8, 6, 70], [9, 6, 62], [10, 6, 50], [11, 6, 38], [12, 6, 45], [13, 6, 55], [14, 6, 48], [15, 6, 40], [16, 6, 35], [17, 6, 45], [18, 6, 62], [19, 6, 75], [20, 6, 78], [21, 6, 68], [22, 6, 52], [23, 6, 35]]
    }
    with open('data.json', 'w', encoding='utf-8') as f:
        json.dump(fallback, f, ensure_ascii=False, indent=2)
    print("✓ Fallback data created")

if __name__ == "__main__":
    main()