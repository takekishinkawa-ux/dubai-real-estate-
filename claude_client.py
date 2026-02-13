"""
Claude API クライアントモジュール
Anthropic Claude APIとの通信を管理する。
"""

import json
import os
import re
from typing import Optional

import anthropic
from dotenv import load_dotenv

load_dotenv()

_client: Optional[anthropic.Anthropic] = None


def get_client() -> anthropic.Anthropic:
    """Anthropicクライアントのシングルトンを返す"""
    global _client
    if _client is None:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError(
                "ANTHROPIC_API_KEY が設定されていません。.env ファイルを確認してください。"
            )
        _client = anthropic.Anthropic(api_key=api_key)
    return _client


def call_claude(prompt: str, system_prompt: str = "", max_tokens: int = 4096,
                temperature: float = 0.7, images: list = None) -> str:
    """Claude APIを呼び出してテキスト応答を取得する。
    images: Claude Vision用の画像データdictのリスト（省略可）
    """
    client = get_client()

    # メッセージ組み立て（画像がある場合はマルチモーダル）
    if images:
        content = []
        for img in images:
            content.append(img)
        content.append({"type": "text", "text": prompt})
        messages = [{"role": "user", "content": content}]
    else:
        messages = [{"role": "user", "content": prompt}]

    kwargs = {
        "model": "claude-sonnet-4-20250514",
        "max_tokens": max_tokens,
        "messages": messages,
        "temperature": temperature,
    }
    if system_prompt:
        kwargs["system"] = system_prompt

    response = client.messages.create(**kwargs)
    return response.content[0].text


def extract_json_from_response(response_text: str) -> Optional[dict]:
    """Claude応答からJSONを抽出する"""
    # ```json ... ``` ブロックを探す
    json_match = re.search(r"```json\s*(.*?)\s*```", response_text, re.DOTALL)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass

    # ``` ... ``` ブロックを試す
    code_match = re.search(r"```\s*(.*?)\s*```", response_text, re.DOTALL)
    if code_match:
        try:
            return json.loads(code_match.group(1))
        except json.JSONDecodeError:
            pass

    # 直接JSONパースを試行
    try:
        return json.loads(response_text)
    except json.JSONDecodeError:
        pass

    # { ... } を探す
    brace_match = re.search(r"\{.*\}", response_text, re.DOTALL)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass

    return None


def update_learning_summary(feedback_entries: list) -> str:
    """フィードバックから学習サマリーを生成する"""
    if not feedback_entries:
        return ""

    feedback_text = "\n".join([
        f"- 評価:{e.get('rating', '?')}/5 | タイプ:{e.get('output_type', '?')} | "
        f"コメント:{e.get('feedback_text', 'なし')}"
        for e in feedback_entries[-20:]
    ])

    prompt = f"""以下はドバイ不動産セールスライティングAIツールに対するユーザーフィードバックの履歴です。

{feedback_text}

これらのフィードバックから、今後のライティング生成で反映すべきポイントを簡潔にまとめてください。
以下の観点でまとめてください：
1. 好まれるトーン・スタイル
2. 避けるべき表現
3. 強調すべきポイント
4. その他の傾向

日本語で200文字以内で簡潔にまとめてください。"""

    return call_claude(prompt, temperature=0.3)
