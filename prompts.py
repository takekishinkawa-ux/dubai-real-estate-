"""
プロンプトテンプレート管理モジュール
ドバイ不動産セールスライティング生成用の各種プロンプトを管理する。
"""

# ファクトシートから構造化データを抽出するプロンプト
EXTRACTION_PROMPT = """あなたはドバイ不動産の専門家です。以下のファクトシート/ブロシュアのテキストから、
不動産物件の情報を構造化して抽出してください。

【抽出すべき項目】
1. プロジェクト名 (Project Name)
2. デベロッパー名 (Developer)
3. 所在地/エリア (Location / Area)
4. 物件タイプ (Property Type: アパートメント / ヴィラ / タウンハウス / ペントハウス等)
5. 間取り (Unit Types: Studio / 1BR / 2BR / 3BR 等)
6. 面積 (Size: sqft)
7. 価格帯 (Starting Price / Price Range)
8. 支払いプラン (Payment Plan)
9. 竣工予定 (Expected Completion / Handover)
10. 主要アメニティ・設備 (Key Amenities)
11. 近隣施設・利便性 (Nearby Landmarks / Connectivity)
12. ユニークセリングポイント (USP / Unique Features)
13. ROI・利回り情報 (ROI / Rental Yield: あれば)
14. サービスチャージ (Service Charge: あれば)

【入力テキスト】
{input_text}

【出力形式】
JSON形式で出力してください。情報が見つからない場合は null を設定してください。
```json
{{
  "project_name": "",
  "developer": "",
  "location": "",
  "property_type": "",
  "unit_types": [],
  "size_sqft": "",
  "price_range": "",
  "payment_plan": "",
  "completion_date": "",
  "amenities": [],
  "nearby_landmarks": [],
  "usp": [],
  "roi_info": null,
  "service_charge": null
}}
```"""

# 不足情報を検出するプロンプト
MISSING_INFO_PROMPT = """以下の不動産物件の構造化データを確認し、セールスライティングを作成する上で
不足している重要な情報を特定してください。

【構造化データ】
{extracted_data}

【判定基準】
- 必須情報（これがないとセールスライティングの品質が大幅に下がる）:
  project_name, developer, location, property_type, unit_types, price_range
- 推奨情報（あるとより良いライティングが可能）:
  amenities, usp, payment_plan, completion_date
- 任意情報（なくても問題ない）:
  roi_info, service_charge, size_sqft

不足している必須・推奨情報をリストアップし、それぞれについて
ユーザーへの質問文を日本語で生成してください。

【出力形式】
JSON形式で出力してください。
```json
{{
  "missing_required": [
    {{"field": "フィールド名", "question": "質問文"}}
  ],
  "missing_recommended": [
    {{"field": "フィールド名", "question": "質問文"}}
  ],
  "is_sufficient": true/false
}}
```"""

# セールスライティング生成プロンプト
SALES_WRITING_PROMPT = """あなたはドバイ不動産のトップセールスコピーライターです。
以下の物件情報をもとに、日本人投資家・購入者向けの魅力的なセールスライティングを作成してください。

【物件情報】
{property_data}

【過去のフィードバックから学んだポイント】
{learned_preferences}

【出力要件】
以下の全セクションを含めてください:

## 1. キャッチコピー（ヘッドライン）
- 3つのバリエーションを提案
- 物件の最大の魅力を端的に伝える

## 2. 物件概要（リード文）
- 150-200文字程度
- 投資家の興味を引く導入

## 3. 立地の魅力
- エリアの将来性
- アクセスや周辺環境

## 4. 物件の特徴・USP
- 箇条書きで5-8項目
- 競合との差別化ポイント

## 5. 投資メリット
- 利回り情報（あれば具体数値）
- ドバイ不動産市場の優位性
- 支払いプランの魅力

## 6. アメニティ・設備
- カテゴリ別に整理

## 7. CTA（行動喚起）
- 問い合わせを促す文言
- 2つのバリエーション

【トーン・スタイル】
- プロフェッショナルかつ洗練された表現
- 数字やファクトを効果的に使用
- 日本人投資家が重視するポイント（安全性、利回り、将来性）を強調
- 過剰な煽りは避け、信頼感のある表現を使用
"""

# 出力タイプ別テンプレート
OUTPUT_TEMPLATES = {
    "full_sales_copy": {
        "name": "フルセールスコピー",
        "description": "全セクション含む完全版セールスライティング",
        "prompt_suffix": "上記の全セクションを含む完全版を作成してください。"
    },
    "social_media": {
        "name": "SNS投稿用",
        "description": "Instagram/Facebook向け短文コピー",
        "prompt_suffix": """上記の情報をもとに、SNS投稿向けの短いコピーを3パターン作成してください。
各パターンは200文字以内で、ハッシュタグも含めてください。"""
    },
    "email_template": {
        "name": "メール配信用",
        "description": "顧客向けメールテンプレート",
        "prompt_suffix": """上記の情報をもとに、見込み顧客に送るメールテンプレートを作成してください。
件名、本文（挨拶→物件紹介→投資メリット→CTA）の構成で。"""
    },
    "listing_description": {
        "name": "ポータル掲載用",
        "description": "不動産ポータルサイト掲載用の物件説明",
        "prompt_suffix": """上記の情報をもとに、不動産ポータルサイトに掲載する物件説明文を
日本語と英語の両方で作成してください。各300-500文字程度。"""
    },
    "investor_brief": {
        "name": "投資家向けブリーフ",
        "description": "投資家向け簡潔な物件サマリー",
        "prompt_suffix": """上記の情報をもとに、投資家向けの簡潔なブリーフを作成してください。
投資判断に必要な数字とポイントを中心に、A4 1枚に収まる分量で。"""
    },
    "whatsapp": {
        "name": "WhatsApp送信用",
        "description": "WhatsAppで顧客に送る物件紹介メッセージ",
        "prompt_suffix": """上記の情報をもとに、WhatsAppで見込み顧客に送る物件紹介メッセージを作成してください。

【WhatsApp向けの制約・ポイント】
- 3パターン作成（初回アプローチ用 / フォローアップ用 / 急ぎ訴求用）
- 各メッセージは最大400文字程度（スマホで読みやすい長さ）
- 改行を効果的に使い、視認性を高める
- 絵文字を適度に使用（🏗️🌴💰📍✨🔑など、不動産に関連するもの）
- 最初の1行で興味を引く（WhatsAppのプレビューに表示される）
- 価格・立地・USPなど最重要ポイントを冒頭に
- 末尾に返信を促すCTA（「ご興味あればお気軽にご返信ください」等）
- コピー＆ペーストでそのまま送れる形式にする
- カジュアルすぎず、かつ堅すぎない丁寧なトーン"""
    }
}

DEFAULT_LEARNED_PREFERENCES = """（まだ学習データがありません。使用を重ねることで、
好みのトーンや表現スタイルが自動的に蓄積されます。）"""
