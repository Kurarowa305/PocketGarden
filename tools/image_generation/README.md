# Slumber Garden 画像生成試行 CLI

Gemini API を使って、Slumber Garden の画像生成プロンプトを試行するための小さな CLI です。

`prompt/verification_image_generation.md` の見出し配下にある fenced code block を読み込み、`{object_key}` などの placeholder を差し替え、任意の入力画像と一緒に Gemini へ送信します。Web UI の結果は `prompt/generated/<trial_id>/<step>/` に保存します。

## セットアップ

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r tools/image_generation/requirements.txt
export GEMINI_API_KEY="YOUR_KEY"
```

または、ローカルだけで使う `.env` を作れます。

```bash
cp tools/image_generation/.env.example tools/image_generation/.env
# tools/image_generation/.env に GEMINI_API_KEY を設定
```

実際の API キーはコミットしないでください。`.env` ファイルと生成画像は git ignore 対象です。
プロンプト日本語訳は Google 翻訳を使うため、翻訳用の API キーは不要です。`deep-translator` が利用できる環境では `GoogleTranslator` を使い、未導入の環境ではGoogle翻訳エンドポイントへ直接フォールバックします。

## プロンプトセクション一覧

```bash
python tools/image_generation/gemini_image_trial.py --list-sections
```

## Web UI

```bash
python tools/image_generation/trial_ui_server.py
```

ブラウザで `http://127.0.0.1:8765` を開きます。

UI では以下を扱えます。

- モデル、画像サイズ、ランク、オブジェクト、座標、footprint、visual、mask、スコアの設定
- 画像生成試行向けに整理した 5 ステップの進行表示
  - 初期庭生成
  - OpenCV解析
  - 生成条件設定
  - 配置・マスク生成
  - AI inpainting
- 左メニューのステップ選択と、ステップ別に表示内容が切り替わるメインワークベンチ
- ワークベンチ下部の「次のステップへ」操作による、出力確認中心の画像試行フロー
- 生成実行は初期庭生成 / AI inpainting の各ステップ内で実行
- 「履歴更新」で現在ステップのスナップショットを現在の `prompt/generated/<trial_id>/` 配下に保存し、Step 1 に戻る
- Step 5 完了後は次のDayのStep 3へ戻り、Step 3〜5をDay 1〜7で繰り返す
- layout情報保存、新画像保存、object履歴保存はUIステップとして表示せず、内部状態として次回生成時に参照
- 1日目〜7日目のランク指定、ランクに応じたオブジェクト選択
- 生成条件で設定したランク・オブジェクトを入力にした配置計算とマスク生成
- 座標系、mask、visual、footprint の図示
- OpenCV解析結果の foundationTopPolygon、庭座標/画像座標イメージ、画像座標overlay の表示
- 生成時プロンプトのレンダリング、編集、日本語訳表示
- 初期画像生成
- 前回画像とマスクを入力にした inpainting 試行
- 前回画像、マスク、重ね合わせ画像のプレビュー
- 楕円マスクの簡易生成
- Step ごとの保存、生成履歴、生成画像、生成時メタデータの確認

## Dry Run

Gemini API を呼ばず、初期状態プロンプトだけをレンダリングします。

```bash
python tools/image_generation/gemini_image_trial.py \
  --section "初期状態生成プロンプト" \
  --dry-run
```

Gemini API を呼ばず、inpainting 用プロンプトだけをレンダリングします。

```bash
python tools/image_generation/gemini_image_trial.py \
  --section "A ランク inpainting" \
  --var object_key=rose_bush \
  --var object_label="Rose Bush" \
  --dry-run
```

## 初期庭画像の生成

```bash
python tools/image_generation/gemini_image_trial.py \
  --section "初期状態生成プロンプト"
```

## inpainting 試行

現在の庭画像とマスク画像を入力画像として Gemini に渡します。マスクの意味はプロンプト側で固定しています。

- 白: 編集対象
- 黒: 保護対象

```bash
python tools/image_generation/gemini_image_trial.py \
  --section "A ランク inpainting" \
  --input-image path/to/current_garden.png \
  --mask-image path/to/mask.png \
  --var object_key=rose_bush \
  --var object_label="Rose Bush"
```

## 共通オプション

```bash
--model gemini-3-pro-image-preview
--aspect-ratio 1:1
--image-size 4K
--out-dir prompt/generated
```

各実行では以下を保存します。

- `prompt.txt`
- `prompt_ja.txt` Google 翻訳が利用できる場合
- `metadata.json`
- `image_00.png` など Gemini が返した画像
- `response.txt` Gemini がテキストを返した場合

Web UI では一連の試行ごとに `prompt/generated/<trial_id>/` を作成し、その配下に `step1_...`、`step2_...` のようなステップ別ディレクトリを保存します。
