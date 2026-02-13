"""
Dubai Real Estate Sales Writing AI Tool
ドバイ不動産セールスライティングAIツール - メインアプリケーション
"""

import json
import streamlit as st

from pdf_parser import process_uploaded_file, SUPPORTED_EXTENSIONS
from claude_client import call_claude, extract_json_from_response, update_learning_summary
from prompts import (
    EXTRACTION_PROMPT,
    MISSING_INFO_PROMPT,
    SALES_WRITING_PROMPT,
    REFERENCE_MESSAGES,
    OUTPUT_TEMPLATES,
    DEFAULT_LEARNED_PREFERENCES,
)
from learning_store import (
    save_feedback,
    get_learned_preferences,
    save_learning_summary,
    save_successful_output,
    get_feedback_stats,
    get_all_feedback,
    get_recent_feedback,
)

# --- ページ設定 ---
st.set_page_config(
    page_title="Dubai RE Sales Writer",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- セッションステート初期化 ---
DEFAULTS = {
    "step": "input",           # input -> review -> generate -> output
    "raw_text": "",
    "uploaded_images": [],     # Claude Vision用の画像データリスト
    "extracted_data": None,
    "missing_info": None,
    "user_additions": {},
    "generated_output": "",
    "selected_output_type": "email_template",
}
for key, val in DEFAULTS.items():
    if key not in st.session_state:
        st.session_state[key] = val


# --- サイドバー ---
def render_sidebar():
    st.sidebar.title("Dubai RE Sales Writer")
    st.sidebar.markdown("---")

    page = st.sidebar.radio(
        "メニュー",
        ["セールスライティング生成", "学習データ・統計", "使い方ガイド"],
        index=0,
    )

    st.sidebar.markdown("---")
    st.sidebar.markdown(
        "<small>Powered by Claude API</small>",
        unsafe_allow_html=True,
    )
    return page


# --- ステップ1: 入力 ---
def render_input_step():
    st.header("Step 1: ファクトシート / ブロシュアを入力")
    st.markdown("デベロッパーからのファクトシートやブロシュアを入力してください。複数ファイルを同時にアップロードできます。")

    supported_types = list(SUPPORTED_EXTENSIONS.keys())

    # --- ファイルアップロード（複数対応）---
    st.subheader("ファイルアップロード")
    uploaded_files = st.file_uploader(
        "ファイルを選択（複数可）",
        type=supported_types,
        accept_multiple_files=True,
        help=f"対応形式: {', '.join(f'.{ext}' for ext in SUPPORTED_EXTENSIONS)}",
    )

    all_texts = []
    all_images = []

    if uploaded_files:
        with st.spinner(f"{len(uploaded_files)} 件のファイルを処理中..."):
            for uf in uploaded_files:
                result = process_uploaded_file(uf)

                if result["success"]:
                    if result["file_type"] == "image":
                        all_images.append(result["image_data"])
                        st.success(f"{result['filename']} - 画像を読み込みました（Claude Visionで解析します）")
                    else:
                        all_texts.append(f"=== {result['filename']} ===\n{result['text']}")
                        st.success(f"{result['filename']} - {len(result['text'])} 文字を抽出")
                else:
                    st.warning(f"{result['filename']} - {result.get('error', '処理に失敗')}")

        # 抽出テキストのプレビュー
        if all_texts:
            with st.expander(f"抽出テキストを確認（{len(all_texts)} ファイル）", expanded=False):
                st.text_area("抽出結果", "\n\n".join(all_texts), height=200, disabled=True)
        if all_images:
            st.info(f"画像 {len(all_images)} 件: Claude Vision APIで直接解析します（ブロシュア画像に最適）")

    # --- テキスト貼り付け（併用可能）---
    st.subheader("テキスト補足入力（任意）")
    extra_text = st.text_area(
        "追加テキストを貼り付け",
        height=150,
        placeholder="ファイルに含まれない追加情報があればここに貼り付けてください（ファイルと併用可）...",
    )
    if extra_text:
        all_texts.append(f"=== 手動入力テキスト ===\n{extra_text}")

    raw_text = "\n\n".join(all_texts)
    has_input = bool(raw_text) or bool(all_images)

    # 出力タイプ選択
    st.markdown("---")
    st.subheader("出力タイプを選択")
    output_type = st.selectbox(
        "生成するライティングの種類",
        options=list(OUTPUT_TEMPLATES.keys()),
        format_func=lambda x: f"{OUTPUT_TEMPLATES[x]['name']} - {OUTPUT_TEMPLATES[x]['description']}",
    )
    st.session_state.selected_output_type = output_type

    # 解析実行ボタン
    st.markdown("---")
    if st.button("情報を解析する", type="primary", disabled=not has_input,
                 use_container_width=True):
        st.session_state.raw_text = raw_text
        st.session_state.uploaded_images = all_images
        _run_extraction(raw_text, all_images)


def _run_extraction(raw_text: str, images: list = None):
    """ファクトシートから情報を抽出し、不足情報を検出する"""
    with st.spinner("Claude が情報を解析中..."):
        # Step 1: 構造化データ抽出
        if not raw_text:
            input_text = "（テキスト情報なし。添付画像から情報を読み取ってください。）"
        else:
            input_text = raw_text

        extraction_response = call_claude(
            EXTRACTION_PROMPT.format(input_text=input_text),
            system_prompt="あなたはドバイ不動産データの構造化抽出の専門家です。画像が含まれる場合は画像内のテキストや情報も読み取って抽出してください。",
            temperature=0.2,
            images=images if images else None,
        )
        extracted = extract_json_from_response(extraction_response)

        if not extracted:
            st.error("情報の抽出に失敗しました。テキストの内容を確認してください。")
            return

        st.session_state.extracted_data = extracted

        # Step 2: 不足情報検出
        missing_response = call_claude(
            MISSING_INFO_PROMPT.format(extracted_data=json.dumps(extracted, ensure_ascii=False, indent=2)),
            system_prompt="あなたは不動産情報の品質チェック専門家です。",
            temperature=0.2,
        )
        missing = extract_json_from_response(missing_response)
        st.session_state.missing_info = missing
        st.session_state.step = "review"
        st.rerun()


# --- ステップ2: 確認・補足 ---
def render_review_step():
    st.header("Step 2: 抽出情報の確認・補足")

    extracted = st.session_state.extracted_data
    missing = st.session_state.missing_info

    # 抽出データ表示
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("抽出された情報")
        _render_extracted_data(extracted)

    with col2:
        st.subheader("不足情報の確認")
        user_additions = _render_missing_info(missing)
        st.session_state.user_additions = user_additions

    # ボタン
    st.markdown("---")
    bcol1, bcol2 = st.columns(2)
    with bcol1:
        if st.button("入力に戻る", use_container_width=True):
            st.session_state.step = "input"
            st.rerun()
    with bcol2:
        if st.button("セールスライティングを生成", type="primary", use_container_width=True):
            # ユーザー補足情報をマージ
            for field, value in user_additions.items():
                if value:
                    st.session_state.extracted_data[field] = value
            st.session_state.step = "generate"
            st.rerun()


def _render_extracted_data(data: dict):
    """抽出データを見やすく表示"""
    field_labels = {
        "project_name": "プロジェクト名",
        "developer": "デベロッパー",
        "location": "所在地",
        "property_type": "物件タイプ",
        "unit_types": "間取り",
        "size_sqft": "面積",
        "price_range": "価格帯",
        "payment_plan": "支払いプラン",
        "completion_date": "竣工予定",
        "amenities": "アメニティ",
        "nearby_landmarks": "近隣施設",
        "usp": "USP",
        "roi_info": "ROI情報",
        "service_charge": "サービスチャージ",
    }
    for key, label in field_labels.items():
        value = data.get(key)
        if value and value != "null":
            if isinstance(value, list):
                st.markdown(f"**{label}:** {', '.join(str(v) for v in value)}")
            else:
                st.markdown(f"**{label}:** {value}")
        else:
            st.markdown(f"**{label}:** :red[未取得]")


def _render_missing_info(missing: dict) -> dict:
    """不足情報をフォームとして表示し、ユーザー入力を収集"""
    user_additions = {}

    if not missing:
        st.info("不足情報の自動検出に失敗しました。必要に応じて下記で補足してください。")
        return user_additions

    is_sufficient = missing.get("is_sufficient", True)

    if is_sufficient:
        st.success("主要情報は揃っています。必要に応じて補足できます。")
    else:
        st.warning("いくつかの重要な情報が不足しています。可能な範囲で補足してください。")

    required = missing.get("missing_required", [])
    recommended = missing.get("missing_recommended", [])

    if required:
        st.markdown("#### 必須情報（不足）")
        for item in required:
            field = item.get("field", "")
            question = item.get("question", "")
            user_additions[field] = st.text_input(
                f"❗ {question}",
                key=f"missing_{field}",
            )

    if recommended:
        st.markdown("#### 推奨情報（あるとより良い）")
        for item in recommended:
            field = item.get("field", "")
            question = item.get("question", "")
            user_additions[field] = st.text_input(
                question,
                key=f"missing_{field}",
            )

    return user_additions


# --- ステップ3: 生成 ---
def render_generate_step():
    st.header("Step 3: セールスライティング生成中...")

    property_data = st.session_state.extracted_data
    output_type = st.session_state.selected_output_type
    template = OUTPUT_TEMPLATES[output_type]

    # 学習済みの好みを取得
    learned = get_learned_preferences()
    if not learned:
        learned = DEFAULT_LEARNED_PREFERENCES

    progress = st.progress(0, text="プロンプトを準備中...")

    # プロンプト構築
    full_prompt = SALES_WRITING_PROMPT.format(
        property_data=json.dumps(property_data, ensure_ascii=False, indent=2),
        learned_preferences=learned,
        reference_messages=REFERENCE_MESSAGES,
    )
    full_prompt += f"\n\n【出力指定】\n{template['prompt_suffix']}"

    progress.progress(30, text="Claude がライティングを生成中...")

    # Claude呼び出し
    result = call_claude(
        full_prompt,
        system_prompt="あなたはドバイ在住の日本人不動産エージェントです。参考メッセージの人格・口調を完全に憑依させ、まるで本人が書いたかのような自然なメッセージを日本語で作成してください。コピーライター的な作り物感は絶対に避けてください。",
        max_tokens=6000,
        temperature=0.8,
    )

    progress.progress(100, text="生成完了！")
    st.session_state.generated_output = result
    st.session_state.step = "output"
    st.rerun()


# --- ステップ4: 出力 ---
def render_output_step():
    st.header("Step 4: 生成結果")

    output_type = st.session_state.selected_output_type
    template = OUTPUT_TEMPLATES[output_type]
    st.caption(f"出力タイプ: {template['name']}")

    # 結果表示
    st.markdown(st.session_state.generated_output)

    # コピーボタン
    st.markdown("---")
    st.code(st.session_state.generated_output, language="markdown")

    # --- フィードバック ---
    st.markdown("---")
    st.subheader("フィードバック")
    st.markdown("このツールはフィードバックから学習し、次回以降の生成品質を向上させます。")

    fcol1, fcol2 = st.columns([1, 3])
    with fcol1:
        rating = st.slider("評価", 1, 5, 3, key="feedback_rating")
    with fcol2:
        feedback_text = st.text_area(
            "コメント（任意）",
            placeholder="例: もう少しフォーマルなトーンが良い / 数字をもっと強調してほしい",
            key="feedback_text",
        )

    revised = st.text_area(
        "修正版（任意: 手動で修正した場合はここに貼り付け）",
        placeholder="AIの出力を手動修正した場合、その修正版をここに貼り付けると学習に活用されます",
        key="revised_output",
        height=150,
    )

    if st.button("フィードバックを送信", type="secondary"):
        project_name = st.session_state.extracted_data.get("project_name", "不明")
        fid = save_feedback(
            project_name=project_name,
            output_type=output_type,
            rating=rating,
            feedback_text=feedback_text,
            original_output=st.session_state.generated_output,
            revised_output=revised,
        )

        # 高評価なら成功事例として保存
        if rating >= 4:
            save_successful_output(
                project_name=project_name,
                output_type=output_type,
                property_data=st.session_state.extracted_data,
                output_text=revised if revised else st.session_state.generated_output,
            )

        # 定期的に学習サマリーを更新
        all_fb = get_all_feedback()
        if len(all_fb) % 5 == 0 and len(all_fb) > 0:
            with st.spinner("学習データを更新中..."):
                summary = update_learning_summary(all_fb)
                save_learning_summary(summary)

        st.success(f"フィードバックを保存しました (ID: {fid})。ありがとうございます！")

    # アクションボタン
    st.markdown("---")
    acol1, acol2, acol3 = st.columns(3)
    with acol1:
        if st.button("別タイプで再生成", use_container_width=True):
            st.session_state.step = "input"
            st.rerun()
    with acol2:
        if st.button("同じ物件で再生成", use_container_width=True):
            st.session_state.step = "generate"
            st.rerun()
    with acol3:
        if st.button("新しい物件を入力", use_container_width=True):
            for key, val in DEFAULTS.items():
                st.session_state[key] = val
            st.rerun()


# --- 学習データ・統計ページ ---
def render_stats_page():
    st.header("学習データ・統計")

    stats = get_feedback_stats()

    # 概要
    mcol1, mcol2, mcol3 = st.columns(3)
    with mcol1:
        st.metric("総フィードバック数", stats["total"])
    with mcol2:
        st.metric("平均評価", f"{stats['avg_rating']}/5" if stats["total"] > 0 else "-")
    with mcol3:
        st.metric("出力タイプ数", len(stats.get("by_type", {})))

    # タイプ別統計
    if stats.get("by_type"):
        st.subheader("出力タイプ別統計")
        for otype, data in stats["by_type"].items():
            tname = OUTPUT_TEMPLATES.get(otype, {}).get("name", otype)
            st.markdown(f"**{tname}**: {data['count']}件 / 平均評価 {data['avg_rating']}/5")

    # 学習サマリー
    st.markdown("---")
    st.subheader("現在の学習サマリー")
    learned = get_learned_preferences()
    if learned:
        st.info(learned)
    else:
        st.caption("まだ学習データがありません。フィードバックを送信すると自動的に蓄積されます。")

    # フィードバック履歴
    st.markdown("---")
    st.subheader("直近のフィードバック")
    recent = get_recent_feedback(10)
    if recent:
        for entry in reversed(recent):
            with st.expander(
                f"#{entry['id']} | {entry.get('project_name', '?')} | "
                f"{'★' * entry.get('rating', 0)} | {entry.get('timestamp', '')[:10]}"
            ):
                st.markdown(f"**出力タイプ:** {entry.get('output_type', '?')}")
                st.markdown(f"**コメント:** {entry.get('feedback_text', 'なし')}")
                if entry.get("revised_output"):
                    st.markdown("**修正版あり**")
    else:
        st.caption("フィードバック履歴はまだありません。")

    # 手動学習更新
    st.markdown("---")
    if st.button("学習サマリーを手動更新"):
        all_fb = get_all_feedback()
        if all_fb:
            with st.spinner("学習データを更新中..."):
                summary = update_learning_summary(all_fb)
                save_learning_summary(summary)
            st.success("学習サマリーを更新しました。")
        else:
            st.warning("フィードバックデータがまだありません。")


# --- 使い方ガイドページ ---
def render_guide_page():
    st.header("使い方ガイド")

    st.markdown("""
### 基本的な使い方

1. **ファクトシートを入力**
   - 複数ファイルを同時にアップロード可能（PDF、画像、Word、テキスト）
   - テキスト補足入力も併用可能
   - 出力タイプ（メール用、WhatsApp用）を選択

2. **抽出情報を確認**
   - AIが自動的に物件情報を構造化して抽出
   - 不足情報があれば質問形式で表示されるので、分かる範囲で補足

3. **セールスライティングを生成**
   - Claude がプロフェッショナルなセールスコピーを生成
   - 複数のセクション（キャッチコピー、物件概要、投資メリット等）を含む

4. **フィードバックで学習**
   - 生成結果を1-5で評価
   - コメントで具体的な改善点を伝える
   - 手動修正した場合は修正版を貼り付け
   - これらが蓄積され、次回以降の生成品質が向上

### 出力タイプについて

| タイプ | 用途 |
|--------|------|
| メール配信用 | 顧客向けの詳しい物件紹介メール |
| WhatsApp送信用 | WhatsAppで送る物件紹介メッセージ(3パターン) |

### 学習機能について

このツールは使うほど賢くなります:
- フィードバックの評価とコメントからトーンや表現の好みを学習
- 手動修正された内容から、望ましい出力スタイルを理解
- 5件のフィードバックごとに自動で学習サマリーを更新
- 「学習データ・統計」ページで蓄積状況を確認可能

### セットアップ

1. `.env` ファイルに `ANTHROPIC_API_KEY` を設定
2. `pip install -r requirements.txt` で依存関係をインストール
3. `streamlit run app.py` で起動
""")


# --- メインルーティング ---
def main():
    page = render_sidebar()

    if page == "セールスライティング生成":
        step = st.session_state.step
        if step == "input":
            render_input_step()
        elif step == "review":
            render_review_step()
        elif step == "generate":
            render_generate_step()
        elif step == "output":
            render_output_step()
    elif page == "学習データ・統計":
        render_stats_page()
    elif page == "使い方ガイド":
        render_guide_page()


if __name__ == "__main__":
    main()
