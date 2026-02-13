# Dubai Real Estate Sales Writing AI Tool

ドバイ不動産デベロッパーのファクトシート/ブロシュアから、プロフェッショナルなセールスライティングを自動生成するAIツール。

## 機能

- **PDF/テキスト入力** - ファクトシートのPDFアップロードまたはテキスト貼り付けに対応
- **自動情報抽出** - 物件名、価格、アメニティ等を構造化抽出
- **不足情報の確認** - 重要情報が欠けている場合、ユーザーに質問形式で確認
- **5種類の出力タイプ** - フルコピー / SNS用 / メール用 / ポータル掲載用 / 投資家ブリーフ
- **フィードバック学習** - 評価・修正を蓄積し、生成品質を継続的に改善
- **統計ダッシュボード** - フィードバック統計と学習状況を可視化

## セットアップ

```bash
# 依存関係インストール
pip install -r requirements.txt

# 環境変数設定
cp .env.example .env
# .env を編集して ANTHROPIC_API_KEY を設定

# 起動
streamlit run app.py
```

## 必要な環境変数

| 変数名 | 説明 |
|--------|------|
| `ANTHROPIC_API_KEY` | Anthropic Claude API キー |

## プロジェクト構成

```
├── app.py              # Streamlit メインアプリケーション
├── claude_client.py    # Claude API クライアント
├── pdf_parser.py       # PDF 解析モジュール
├── prompts.py          # プロンプトテンプレート管理
├── learning_store.py   # フィードバック学習データ管理
├── requirements.txt    # Python 依存関係
├── .env.example        # 環境変数テンプレート
├── .streamlit/
│   └── config.toml     # Streamlit テーマ設定
└── data/               # 学習データ (自動生成, gitignore済)
```

## 使い方

1. サイドバーから「セールスライティング生成」を選択
2. ファクトシートのPDFをアップロード or テキスト貼り付け
3. 出力タイプを選択して「情報を解析する」
4. 抽出情報を確認し、不足情報があれば補足
5. 「セールスライティングを生成」で実行
6. 生成結果を評価・フィードバック

## 社内共有

Streamlit Cloud または社内サーバーにデプロイして共有可能:

```bash
# Streamlit Cloud: GitHubリポジトリを接続するだけ
# 社内サーバー:
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```
