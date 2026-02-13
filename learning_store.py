"""
学習データストアモジュール
フィードバックや修正履歴を蓄積し、生成品質を継続的に改善する。
"""

import json
import os
from datetime import datetime
from pathlib import Path

DATA_DIR = Path("data")
FEEDBACK_FILE = DATA_DIR / "feedback_store.json"
LEARNING_FILE = DATA_DIR / "learning_history.json"


def _ensure_data_dir():
    DATA_DIR.mkdir(exist_ok=True)


def _load_json(filepath: Path) -> dict:
    if filepath.exists():
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"entries": [], "summary": ""}


def _save_json(filepath: Path, data: dict):
    _ensure_data_dir()
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def save_feedback(project_name: str, output_type: str, rating: int,
                  feedback_text: str, original_output: str, revised_output: str = ""):
    """ユーザーフィードバックを保存する"""
    store = _load_json(FEEDBACK_FILE)
    entry = {
        "id": len(store["entries"]) + 1,
        "timestamp": datetime.now().isoformat(),
        "project_name": project_name,
        "output_type": output_type,
        "rating": rating,
        "feedback_text": feedback_text,
        "original_output": original_output,
        "revised_output": revised_output,
    }
    store["entries"].append(entry)
    _save_json(FEEDBACK_FILE, store)
    return entry["id"]


def get_all_feedback() -> list:
    """全フィードバックを取得"""
    store = _load_json(FEEDBACK_FILE)
    return store["entries"]


def get_recent_feedback(n: int = 10) -> list:
    """直近n件のフィードバックを取得"""
    store = _load_json(FEEDBACK_FILE)
    return store["entries"][-n:]


def save_learning_summary(summary: str):
    """学習サマリーを更新する"""
    data = _load_json(LEARNING_FILE)
    data["summary"] = summary
    data["last_updated"] = datetime.now().isoformat()
    _save_json(LEARNING_FILE, data)


def get_learning_summary() -> str:
    """現在の学習サマリーを取得"""
    data = _load_json(LEARNING_FILE)
    return data.get("summary", "")


def save_successful_output(project_name: str, output_type: str,
                           property_data: dict, output_text: str):
    """高評価だった出力を学習データとして保存"""
    data = _load_json(LEARNING_FILE)
    if "successful_examples" not in data:
        data["successful_examples"] = []
    data["successful_examples"].append({
        "timestamp": datetime.now().isoformat(),
        "project_name": project_name,
        "output_type": output_type,
        "property_data_summary": {
            "project_name": property_data.get("project_name", ""),
            "developer": property_data.get("developer", ""),
            "location": property_data.get("location", ""),
            "property_type": property_data.get("property_type", ""),
        },
        "output_text": output_text,
    })
    # 最新50件のみ保持
    data["successful_examples"] = data["successful_examples"][-50:]
    _save_json(LEARNING_FILE, data)


def get_learned_preferences() -> str:
    """学習済みの好みを整理して返す"""
    summary = get_learning_summary()
    feedback_entries = get_recent_feedback(20)

    if not summary and not feedback_entries:
        return ""

    preferences = []
    if summary:
        preferences.append(f"【学習サマリー】\n{summary}")

    if feedback_entries:
        high_rated = [e for e in feedback_entries if e.get("rating", 0) >= 4]
        low_rated = [e for e in feedback_entries if e.get("rating", 0) <= 2]

        if high_rated:
            preferences.append("【高評価だったポイント】")
            for e in high_rated[-5:]:
                if e.get("feedback_text"):
                    preferences.append(f"- {e['feedback_text']}")

        if low_rated:
            preferences.append("【改善が必要だったポイント】")
            for e in low_rated[-5:]:
                if e.get("feedback_text"):
                    preferences.append(f"- {e['feedback_text']}")

    return "\n".join(preferences)


def get_feedback_stats() -> dict:
    """フィードバック統計を返す"""
    entries = get_all_feedback()
    if not entries:
        return {"total": 0, "avg_rating": 0, "by_type": {}}

    total = len(entries)
    avg_rating = sum(e.get("rating", 0) for e in entries) / total

    by_type = {}
    for e in entries:
        otype = e.get("output_type", "unknown")
        if otype not in by_type:
            by_type[otype] = {"count": 0, "total_rating": 0}
        by_type[otype]["count"] += 1
        by_type[otype]["total_rating"] += e.get("rating", 0)

    for k in by_type:
        by_type[k]["avg_rating"] = round(
            by_type[k]["total_rating"] / by_type[k]["count"], 1
        )

    return {"total": total, "avg_rating": round(avg_rating, 1), "by_type": by_type}
