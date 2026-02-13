# 超初心者向け セットアップガイド（Mac版）

このガイドでは、ドバイ不動産セールスライティングAIツールを
お使いのMacで動かすまでの手順を、一つ一つ解説します。

---

## 全体の流れ（所要時間: 約15分）

```
Step 0: ターミナルを開く
Step 1: Pythonが入っているか確認する
Step 2: このプロジェクトをダウンロードする
Step 3: 必要なライブラリをインストールする
Step 4: APIキーを設定する
Step 5: ツールを起動する
```

---

## Step 0: ターミナルを開く

**ターミナルとは？**
パソコンに文字で命令を送るアプリです。
普段はアイコンをクリックして操作しますが、
ターミナルでは文字（コマンド）を打って操作します。

**開き方:**
1. キーボードで `Command + スペース` を押す（Spotlight検索が開く）
2. 「ターミナル」と入力する
3. 表示された「ターミナル.app」をクリック

黒い（または白い）画面が開けばOKです。
以降の手順は、すべてこのターミナルにコマンドを打ち込みます。

> コマンドを打ったら、必ず `Enter` キーを押して実行してください。

---

## Step 1: Pythonが入っているか確認する

**Pythonとは？**
このツールを動かすためのプログラミング言語です。
ツール自体がPythonで書かれているので、まずPCにPythonが必要です。

**確認コマンド:**
```bash
python3 --version
```

**成功の場合（そのままStep 2へ）:**
```
Python 3.11.5    ← バージョン番号が出ればOK（3.9以上ならなんでもOK）
```

**失敗の場合（Pythonが入っていない）:**
```
command not found: python3
```
↓ この場合、Pythonをインストールします:

```bash
# Homebrewをインストール（Macのパッケージ管理ツール）
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# HomebrewでPythonをインストール
brew install python
```

インストール後、もう一度 `python3 --version` で確認してください。

---

## Step 2: このプロジェクトをダウンロードする

**何をしているか？**
GitHubというコード共有サービスから、このツールのファイル一式を
あなたのPCにコピー（クローン）しています。

```bash
# ホームフォルダに移動
cd ~

# プロジェクトをダウンロード
git clone https://github.com/takekishinkawa-ux/dubai-real-estate-.git

# ダウンロードしたフォルダに移動
cd dubai-real-estate-

# 正しいブランチ（バージョン）に切り替え
git checkout claude/dubai-realestate-ai-tool-59g3J
```

> **「git が見つからない」と言われた場合:**
> ```bash
> brew install git
> ```
> を実行してから、もう一度上のコマンドを試してください。

---

## Step 3: 必要なライブラリをインストールする

**何をしているか？**
このツールが使う「部品」（ライブラリ）をインターネットからダウンロードしています。
料理で例えると、レシピ（コード）は Step 2 で手に入りましたが、
ここでは食材（ライブラリ）を揃えている段階です。

```bash
pip3 install -r requirements.txt
```

**インストールされるもの:**
| ライブラリ名 | 役割 |
|-------------|------|
| streamlit | ツールの画面（UI）を作る |
| anthropic | Claude AI と通信する |
| pdfplumber | PDFファイルを読み取る |
| Pillow | 画像を処理する |
| python-dotenv | 設定ファイル(.env)を読み込む |

数分かかることがあります。
`Successfully installed ...` と表示されれば成功です。

> **エラーが出た場合:**
> ```bash
> python3 -m pip install -r requirements.txt
> ```
> こちらを試してください。

---

## Step 4: APIキーを設定する

**APIキーとは？**
Claude AI を使うための「パスワード」のようなものです。
このツールは裏でClaude AIに文章生成をお願いしています。
そのために、Anthropic社から発行されるキーが必要です。

### 4-1. APIキーを取得する

1. ブラウザで https://console.anthropic.com/ にアクセス
2. アカウントを作成（またはログイン）
3. 左メニューの「API Keys」をクリック
4. 「Create Key」をクリック
5. 名前をつけて（例: `dubai-tool`）作成
6. 表示されたキー（`sk-ant-...` で始まる文字列）をコピー

> **重要:** キーは一度しか表示されません。必ずコピーしてください。
> APIの利用には従量課金が発生します（1回の生成で数円〜数十円程度）。

### 4-2. キーをツールに設定する

```bash
# テンプレートファイルをコピーして .env ファイルを作成
cp .env.example .env

# .env ファイルを編集する（テキストエディタが開きます）
open -e .env
```

開いたファイルの中身:
```
ANTHROPIC_API_KEY=sk-ant-xxxxx
```

`sk-ant-xxxxx` の部分を、Step 4-1 でコピーした本物のキーに書き換えてください。

書き換え後:
```
ANTHROPIC_API_KEY=sk-ant-api03-あなたの本物のキーをここに貼り付け
```

**保存:** `Command + S` → ファイルを閉じる

---

## Step 5: ツールを起動する

**何をしているか？**
Streamlitというフレームワークを使って、
ブラウザ上で動くツールの画面を立ち上げています。

```bash
streamlit run app.py
```

**成功するとこう表示されます:**
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

自動的にブラウザが開きます。開かない場合は、
ブラウザで `http://localhost:8501` にアクセスしてください。

**ツールの画面が表示されれば、セットアップ完了です！**

---

## 使い方（ツールが起動した後）

### 1. ファクトシートを入力
- 「PDF アップロード」→ デベロッパーのPDFファイルを選択
- または「テキスト貼り付け」→ 内容をコピペ
- 下部で出力タイプを選択（フルコピー / SNS用 / メール用 など）
- **「情報を解析する」ボタン**をクリック

### 2. 抽出情報を確認
- AIが自動で物件情報を読み取って表示します
- 赤字で「未取得」と表示された項目が不足情報です
- 右側に質問が表示されるので、分かる範囲で入力してください
- **「セールスライティングを生成」ボタン**をクリック

### 3. 生成結果を受け取る
- 数秒〜十数秒待つと、セールスコピーが表示されます
- 下部のコードブロックからコピーできます

### 4. フィードバックで育てる
- 1〜5で評価し、改善コメントを入れると次回以降に反映されます
- 手動で修正した文章を貼り付けると、より精度が上がります

---

## ツールの終了方法

ターミナルに戻って `Ctrl + C`（Control キーを押しながら C）を押すと停止します。

---

## 2回目以降の起動方法

毎回 Step 1〜4 をやる必要はありません。以下の2行だけでOKです:

```bash
cd ~/dubai-real-estate-
streamlit run app.py
```

---

## 社内の他メンバーへの共有方法

### 方法A: 各自のPCで動かす（簡単）
このガイドのURLを共有して、各自でセットアップしてもらう。
APIキーは共有のものを1つ用意すると楽です。

### 方法B: 1台のPCで動かして社内LANで共有（おすすめ）
```bash
streamlit run app.py --server.address 0.0.0.0
```
で起動すると、同じWiFiに繋がっている他のPCから
`http://あなたのIPアドレス:8501` でアクセスできます。

自分のIPアドレスは以下で確認:
```bash
ipconfig getifaddr en0
```

### 方法C: Streamlit Cloudにデプロイ（最も楽に共有）
1. https://share.streamlit.io/ にアクセス
2. GitHubアカウントでログイン
3. このリポジトリを選択してデプロイ
4. 共有URLが発行されるので、社内メンバーに配布

---

## よくあるトラブル

| 症状 | 対処法 |
|------|--------|
| `command not found: python3` | Step 1 の Python インストールを実施 |
| `command not found: pip3` | `python3 -m pip install -r requirements.txt` を使う |
| `ANTHROPIC_API_KEY が設定されていません` | Step 4 の .env ファイル設定を確認 |
| ブラウザが開かない | `http://localhost:8501` を手動で開く |
| `ModuleNotFoundError` | Step 3 をもう一度実行 |
| PDF がうまく読み取れない | 「テキスト貼り付け」で手動コピペを試す |
