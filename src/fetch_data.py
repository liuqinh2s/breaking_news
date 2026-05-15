"""
fetch_data.py — Fetch token data from liuqinh2s/token_trader data branch.

Clones the data branch, extracts all token names/symbols/descriptions
from queue.json and recent scan files, outputs to data/raw_tokens.json.
"""

import json
import os
import subprocess
import sys
from datetime import datetime, timezone, timedelta

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
REPO_URL = "https://github.com/liuqinh2s/token_trader.git"
CLONE_DIR = "/tmp/token_trader_data"


def fetch_data_branch():
    """Clone only the data branch (shallow) from token_trader."""
    if os.path.exists(CLONE_DIR):
        subprocess.run(["rm", "-rf", CLONE_DIR], check=True)

    print("[FETCH] Cloning data branch from token_trader...")
    subprocess.run(
        ["git", "clone", "--branch", "data", "--depth", "1", "--single-branch",
         REPO_URL, CLONE_DIR],
        check=True, capture_output=True, text=True,
    )
    print("[FETCH] Clone complete.")


def load_queue_tokens(data_path):
    """Load tokens from queue.json."""
    queue_file = os.path.join(data_path, "queue.json")
    if not os.path.exists(queue_file):
        print("[FETCH] queue.json not found")
        return [], {}, []

    with open(queue_file, "r", encoding="utf-8") as f:
        data = json.load(f)

    tokens = data.get("tokens", [])
    eliminated = data.get("eliminated", [])
    name_index = data.get("nameIndex", {})

    print(f"[FETCH] queue.json: {len(tokens)} tokens, {len(eliminated)} eliminated, {len(name_index)} name entries")
    return tokens, name_index, eliminated


def load_scan_tokens(data_path):
    """Load tokens from recent scan JSON files."""
    all_tokens = []
    scan_files = sorted(
        [f for f in os.listdir(data_path)
         if f.endswith(".json") and f != "queue.json" and f != "smart_money.json"],
        reverse=True,
    )

    # Only process last 48h of scan files
    cutoff = datetime.now(timezone.utc) - timedelta(hours=48)
    count = 0
    for fname in scan_files:
        try:
            stem = fname.replace(".json", "")
            parts = stem.split("T")
            if len(parts) != 2:
                continue
            time_part = parts[1].replace("-", ":")
            file_date = datetime.fromisoformat(f"{parts[0]}T{time_part}+00:00")
            if file_date < cutoff:
                continue
        except (ValueError, IndexError):
            continue

        filepath = os.path.join(data_path, fname)
        with open(filepath, "r", encoding="utf-8") as f:
            scan = json.load(f)

        for key in ("tokens", "queue", "breakthroughTokens", "eliminatedThisRound", "rejectedAtEntry"):
            for t in scan.get(key, []):
                all_tokens.append(t)
        count += 1

    print(f"[FETCH] Loaded {count} scan files, {len(all_tokens)} token records")
    return all_tokens


def extract_token_info(tokens, name_index, eliminated, scan_tokens):
    """Extract and deduplicate token name/symbol/description with frequency."""
    # Build frequency from nameIndex
    freq_map = {}
    for name, info in name_index.items():
        name_lower = name.strip()
        if len(name_lower) < 2:
            continue
        addr_count = len(info.get("addrs", []))
        if addr_count < 2:
            continue
        freq_map[name_lower] = {
            "name": name_lower,
            "count": addr_count,
            "lastSeen": info.get("lastSeen", 0),
        }

    # Build token detail map (address -> best info)
    token_map = {}
    all_sources = tokens + eliminated + scan_tokens
    for t in all_sources:
        addr = t.get("address", "")
        if not addr:
            continue
        name = t.get("name", "").strip()
        symbol = t.get("symbol", "").strip()
        descr = str(t.get("descr", "")).strip()
        holders = t.get("holders", 0)
        progress = t.get("progress", 0)
        created_at = t.get("createdAt", 0)

        if addr not in token_map or holders > token_map[addr].get("holders", 0):
            token_map[addr] = {
                "address": addr,
                "name": name,
                "symbol": symbol,
                "descr": descr[:300] if descr and descr != "?" else "",
                "holders": holders,
                "progress": progress,
                "createdAt": created_at,
                "price": t.get("price", 0),
                "socialLinks": t.get("socialLinks", {}),
                "source": t.get("source", ""),
            }

    # Sort frequencies descending
    freq_list = sorted(freq_map.values(), key=lambda x: x["count"], reverse=True)

    # Sort tokens by holders descending
    token_list = sorted(token_map.values(), key=lambda x: x["holders"], reverse=True)

    return freq_list, token_list


def main():
    os.makedirs(DATA_DIR, exist_ok=True)

    fetch_data_branch()

    data_path = os.path.join(CLONE_DIR, "data")
    if not os.path.exists(data_path):
        print("[FETCH] ERROR: data/ directory not found in cloned repo")
        sys.exit(1)

    tokens, name_index, eliminated = load_queue_tokens(data_path)
    scan_tokens = load_scan_tokens(data_path)
    freq_list, token_list = extract_token_info(tokens, name_index, eliminated, scan_tokens)

    output = {
        "fetchTime": datetime.now(timezone.utc).isoformat(),
        "totalTokens": len(token_list),
        "totalNames": len(freq_list),
        "frequencies": freq_list[:500],
        "tokens": token_list[:1000],
    }

    out_path = os.path.join(DATA_DIR, "raw_tokens.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=1)

    print(f"[FETCH] Output: {len(freq_list)} frequencies, {len(token_list)} unique tokens -> {out_path}")


if __name__ == "__main__":
    main()
