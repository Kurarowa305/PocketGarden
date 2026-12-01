# Slumber Garden 庭生成 開発ポータル

テーマとシードを指定して庭を生成し、テーマ資料や成長結果を確認するためのローカル開発ポータルです。

- ポータル直下に起動スクリプト、配置・成長計算、レンダリング処理があります。
- `web/` にHTML・JS・CSSと表示用のアセットがあります。
- `themes/` にテーマ別のBlenderシーンと設定があります。
- `generated/` にローカルでの生成結果を保存します。

## 植え付けと成長を試す

Blender 4.5 LTSとNode.jsを用意して、リポジトリのルートから実行します。

```bash
python3 -m pip install -r garden-generation-dev-portal/requirements.txt Pillow
python3 garden-generation-dev-portal/serve.py
```

起動後は[テーマ資料](http://127.0.0.1:8765/)と[生成を試す](http://127.0.0.1:8765/generate)を開けます。生成ごとにBlenderを起動します。Blenderの実行ファイルを指定する場合は `--blender /path/to/blender` を付けます。

テーマ資料は [web/index.html](web/index.html) をブラウザーで直接開いても閲覧できます。庭の生成と生成履歴の閲覧にはローカルサーバーが必要です。

「生成を試す」でテーマ・配置シード・成長シードを指定すると、Blenderで0〜7ステップを描画します。習慣の達成1回を1ステップとし、1〜3ステップ目に植え付け、4〜7ステップ目は植えた植物が育ちます。種類や個体ごとに成長が進むタイミングが異なり、7ステップ目で全植栽が最終段階に達します。詳しくは[配置と成長の仕組み](web/seeds.html)を参照してください。

結果ページでは各ステップの画像、植栽数、成長段階を確認でき、原寸PNG、成長記録JSON、7ステップ目のBlenderシーンを取得できます。生成ごとにBlenderを実行し、結果は `generated/growth-results/` に保存します。旧方式で保存した画像と成長記録も履歴から確認できます。

成長状態は `simulate_growth.cjs` が共通エンジン `web/growth-engine.js` で計算し、`render_growth_scene.py` がテーマごとの3Dモデルで描画します。全テーマの成長を確認するには、ポータルに必要なPython環境で `node garden-generation-dev-portal/test_habit_growth.cjs` を実行してください。

## 既存のBlenderレンダリング試作


Grab3Dなどのモデルを使う3D庭園の試作です。Blender 4.5 LTSとPython 3.10以降を使用します。土台は8 m四方で、土の地面に途中で枝分かれする曲線の石畳を敷きます。道の除外帯の半幅は0.6 mです。

## アセットを用意する

リポジトリのルートで `python3 garden-generation-dev-portal/prepare_cartoon.py` を実行すると、カタログのモデルを取得します。手動取得が必要なアセットは、スクリプトが配布リンクと配置先を表示します。

## レンダリングする

リポジトリのルートで、次のコマンドを実行します。

```bash
blender -b --python-exit-code 1 --python garden-generation-dev-portal/render.py -- cartoon
```

既定シードは42で、評価列は `C A S B missing S A` です。`--ranks` で7日分を指定できます。

アセットは原則として配布時の寸法を保ち、大きすぎるモデルだけを区分別の上限内に縮めます。各日の候補は、モデルの境界から計算した地面上の円で、土台・道・既存アセットとの干渉を判定します。花・草・低木は元モデル50点を配置・回転・サイズを変えてまとめ、群生全体の占有円を使います。木、生け垣、ランドマーク、植栽付きのプランターとトレリスは元の1点を使います。モデルや群生全体から求めた半径に0.5を掛け、衝突判定と距離の評価に使います。モデルの寸法は維持します。未記録日も報告上は未記録です。配置にはCを使います。

既定のルールベースでは、配置可能なアセットの中で、使用回数が少ない候補を優先します。同数の場合はカタログ順です。Aは花8種から1種、通常のSは同じ候補から異なる2種を順に試します。Sでランドマークを配置できる場合はランドマークが優先されます。場所は有効な候補すべてから直接選びます。ランドマークを含む全アセットで、道の除外帯の縁との間隔と最寄りの既存要素との間隔をともに0 cmに近づけます。2つの間隔の合計が最小の候補を選び、同点なら庭の中央に近い候補を優先します。既存要素がなければ道との間隔を評価します。`--selector decisions` を指定すると、環境変数 `GEMINI_API_KEY` を使い、アセット選択と配置選択をGemini Decision 1のDecisions APIに順に問い合わせます。モデルには仮の睡眠評価、アセット名、配置座標などのテキスト情報を渡します。 [Decisions API](https://aistudio.google.com/docs/decisions-api)

各試行の出力先は `garden-generation-dev-portal/generated/runs/` です。初期の庭と7日間のPNG、日々の配置・候補の検査結果・採用スコア・処理時間を記録した `scene.json`、最後のシーンを保存した `day-07.blend` を出力します。

## HTML資料

曲線の石畳で実行したルールベースの試行フォルダーを、Pillowを利用できるPythonで `python3 garden-generation-dev-portal/build_report.py <試行フォルダー> <出力先>` に渡すと、実施結果をHTMLに出力できます。各日のフローはログに残した候補と採用点を描画します。

### コテージガーデンの完成案

サーバーで使う Python に `python3 -m pip install -r garden-generation-dev-portal/requirements.txt` で区画計算の依存パッケージを入れます。Blender の内蔵 Python は生成済みの頂点座標を読み込みます。

`procedural_cottage.py` がシード0を含む全シードについて園路を生成し、土台から舗装を差し引いて芝生・花壇を決定します。 土台の20〜30%を占める外縁の芝生を優先し、園路の半幅だけ縮めると分断される芝生や、植栽の奥行きが不足する区画を除きます。園路に囲まれる芝生は土台の20%以上を必要とします。`check_cottage_completion.cjs` は、個体差を含む成長計算で7ステップ目に完成することを検証します。

芝生はすべてのコテージガーデンの完成案に1面設け、舗装や土台の縁に囲まれた一区画全体を使います。

`blender -b --python-exit-code 1 --python garden-generation-dev-portal/render_layout_gallery.py` で基準シード0と、無作為抽出して `gallery-seeds.json` に保存した10シードの完成PNGとシード0の土台を再描画できます。植物23種の成長途中のモデルと各段階の掲載画像は `blender -b --python-exit-code 1 --python garden-generation-dev-portal/themes/cottage-review/build_stages.py` で再生成できます。

## テーマページ

テーマごとに配置生成の手順とアセットを掲載しています。生成画面で0〜7日目を試せるのは、コテージ・ナチュラル・ローズ・ホワイトの4テーマです。

- [初夏の英国コテージガーデン](web/index.html) `/`
- [春の英国ナチュラルガーデン](web/spring-natural.html) `/themes/spring-natural`
- [春の英国ローズガーデン](web/spring-rose.html) `/themes/spring-rose`
- [初夏の英国ホワイトガーデン](web/early-summer-white.html) `/themes/early-summer-white`
- [秋の英国ボーダーガーデン](web/autumn-border.html) `/themes/autumn-border` （完成形の資料）

[配置と成長の仕組み](web/seeds.html#score) にテーマ別の植え付けポイントを掲載しています。

ローズガーデンの配置は `python3 garden-generation-dev-portal/rose_layout.py 42` で JSON として確認できます。[完成形10例](web/spring-rose.html#gallery) のシードは `themes/spring-rose/gallery-seeds.json` に保存しています。再描画はリポジトリのルートから `blender -b --python-exit-code 1 --python garden-generation-dev-portal/render_rose_gallery.py` を実行します。末尾に `-- 42` を付けると、そのシードの完成画像を `web/assets/rose-garden-42.png` に出力します。

春の英国ナチュラルガーデンの[シード別の完成形10例](web/spring-natural.html#gallery)は、次のコマンドで再生成できます。末尾に `-- 42` を付けると、指定シードの完成庭を生成します。シードは 0〜4294967295 の整数です。

```sh
blender -b --python-exit-code 1 --python garden-generation-dev-portal/render_spring_natural_gallery.py
```

抽選済みのシードは `themes/spring-natural/gallery-seeds.json`、生成したシーンは同ディレクトリ下の `gardens/garden-<seed>.blend`、掲載画像は `web/assets/spring-natural-garden-<seed>.png` にあります。シーンは親ディレクトリの完成形アセットを相対パスで参照します。


[植物一覧](web/spring-rose.html#plants) では各バラの苗木・新葉・枝葉・つぼみ・開花を比較できます。`themes/spring-rose/plants/` に株・段階ごとの Blender コレクション、`web/assets/` に同名の透過 PNG があります。再作成にはリポジトリのルートで `blender -b --python-exit-code 1 --python garden-generation-dev-portal/build_rose_candidates.py` を実行します。

ローズガーデン専用のツゲ（4段階）とアルケミラ（5段階）は、同じ場所に `rose-foliage-` 接頭辞で保存します。専用モデルと見本の再作成は `blender -b --python-exit-code 1 --python garden-generation-dev-portal/build_rose_foliage.py` を実行します。

[ナチュラルガーデンの生成画面](http://127.0.0.1:8765/generate?theme=spring-natural)では、配置シードと成長シードを指定して0〜7ステップを描画できます。[成長段階の図](web/spring-natural.html#growth)を段階別のPNGとして再描画するには `blender -b --python-exit-code 1 --python garden-generation-dev-portal/spring_natural_growth.py` を実行します。

[ホワイトガーデンの成長段階](web/early-summer-white.html#growth)の専用モデルの掲載画像は `blender -b --python-exit-code 1 --python garden-generation-dev-portal/white_garden_growth.py` で段階別に再描画できます。ナチュラルガーデン共通の植物は共通の画像を参照します。

コテージガーデンの完成形36点は `themes/cottage-review/cottage-mature.blend` に収録しています。モデルと掲載用の単体画像は `blender -b --python-exit-code 1 --python garden-generation-dev-portal/themes/cottage-review/build.py` で再生成できます。

ローズガーデンで使用する従来の土台・構造物とレンガ縁の見本画像は、`blender -b --python-exit-code 1 --python garden-generation-dev-portal/render_theme_asset_previews.py` で再描画できます。
