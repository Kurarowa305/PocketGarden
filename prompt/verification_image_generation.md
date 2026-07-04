# SlumberGarden 画像生成プロンプト試行

## 目的

SlumberGarden の庭画像生成を、サーバー側で決定した配置とマスクを前提に検証する。

この試行では、AI に「空き場所を探させる」のではなく、以下を入力として渡す。

- 現在の庭画像
- inpainting 用マスク
- 追加するオブジェクト種別
- ランク
- テーマ制約

## 前提条件

- 使用モデル: nano banana pro
- 環境: Google AI Studio Playground
- パラメータ: Temperature 1 / Aspect ratio 1:1 / Resolution 4K
- 生成方式: image-to-image ではなく inpainting 前提
- 出力: 入力画像と同じ構図・同じサイズの 1:1 画像

## inpainting 入力

```text
Input image:
- Current garden image.

Input mask:
- White/editable area: region where the new object may be generated.
- Black/protected area: all existing pixels that must remain unchanged.
```

## サーバー側で制御する値

```text
{rank}
S | AA | A | B | C

{object_key}
Example: gazebo, fountain_large, rose_bush, lavender_bush, perennial_plant, clover_patch

{object_label}
Human readable object name in English.
```

## 共通 inpainting 制約

すべてのランク別プロンプトの先頭に入れる。

```text
Based on the provided isometric miniature 3D English garden scene and the provided inpainting mask, add the requested garden element only inside the editable masked area.

[Strict Inpainting Constraint]
Repaint only the white/editable mask area. Preserve every unmasked pixel exactly as it appears in the input image. Do not modify, repaint, blur, shift, resize, remove, or reinterpret any existing object, plant, stone pathway, lawn texture, soil cross-section, foundation edge, shadow, or background outside the mask.

The new object must be physically grounded on the existing lawn within the masked region. Do not place any part of the new object's footprint on the stone paved pathway. Do not place any object outside the square garden foundation or floating above the scene. If the mask touches the pathway or foundation edge, keep the new object's footprint safely on the lawn portion only.

[Style & Camera]
Strictly match the existing scene style: clear 45-degree top-down isometric view, square 1:1 composition, miniature 3D cartoon modeling, soft refined textures, realistic PBR materials, and bright clear daytime lighting with warm sunlight. Match the existing scale, perspective, shadow direction, color temperature, and material finish.

[English Garden Theme]
The new element must feel like part of a classic English garden: natural, layered, slightly dense, botanical, and refined. Prefer organic shapes and gentle contact with nearby plants when the mask allows it, while keeping all existing objects unchanged.

[Final Output]
Return a complete image with the same framing, background margin, camera angle, and overall scale as the input. No text, no labels, no UI elements, no watermark.
```

## 初期状態生成プロンプト

初期画像だけは inpainting ではなく、空の庭土台を生成する。

```text
Generate a clear, 45-degree top-down isometric miniature 3D cartoon scene in a square 1:1 format.

[Strict Composition Constraint]
Maintain a precise isometric perspective. Center a large square foundation in the composition with comfortable soft-colored background margin around all four sides. The complete foundation must be visible and not cut off by the canvas borders.

[Style & Scale]
Create a refined miniature English garden base with soft textures, realistic PBR materials, gentle lifelike lighting, and clean warm daytime shadows. The visual style should be fresh, soothing, and minimalistic.

[Base Detail]
The foundation is currently empty of decorative objects and plants.
- The main surface area, except for the path, is covered in neatly maintained short green lawn.
- A single continuous gently curving stone paved pathway crosses the lawn with no branches and no forks.
- The foundation edges show a clean cross-section of soil.
- Leave enough lawn space on both sides of the pathway for future inpainting additions.

[Background Separation Constraint]
The grass must be clearly separated from the background by color and brightness.
The background must have low saturation and must not be similar to the grass color.

[Final Output]
Use a soft solid-colored background that highlights the main content. No text, no labels, no UI elements, no watermark.
```

## S ランク inpainting

S は 1 回の inpainting で、サーバーが選んだランドマークを 1 個だけ追加する。

対象候補:

| key | object_label |
| --- | --- |
| gazebo | Gazebo |
| fountain_large | Large Fountain |
| circular_flower_bed | Circular Flower Bed |
| fountain_small | Small Fountain |
| birdbath | Birdbath |
| garden_statue | Garden Statue |
| sundial | Sundial |
| decorative_pot | Decorative Pot |
| small_statue | Small Statue |
| mini_fountain | Mini Fountain |

```text
{COMMON_INPAINTING_CONSTRAINT}

[Object Request]
Add exactly one {object_label}. The object key is {object_key}. Do not choose a different object type.

This should be a prominent signature feature for a classic English garden, but it must still fit naturally within the masked lawn region. Keep the object's footprint fully on lawn. It may be visually rich and detailed, but it must not overpower the existing miniature scale.

[Placement]
Use the server-selected masked region as the only placement area.

[Rank Behavior]
Rank S should feel like a meaningful garden milestone: refined, memorable, and visually central within its local region.
```

## AA ランク inpainting

AA は 1 回の inpainting で 2 つの A 相当オブジェクトを追加する。

対象候補:

| key | object_label |
| --- | --- |
| rose_bush | Rose Bush |
| lavender_bush | Lavender Bush |
| hydrangea_bush | Hydrangea Bush |
| delphinium | Delphinium |
| foxglove | Foxglove |
| small_flowering_tree | Small Flowering Tree |
| flower_cluster | Flower Cluster |

### AA pair prompt

```text
{COMMON_INPAINTING_CONSTRAINT}

[Object Request]
Add exactly two modest flowering accent features inside the editable masked areas. Use the requested object types exactly:
- Object 1: {object_label_1}, key {object_key_1}
- Object 2: {object_label_2}, key {object_key_2}

Each object should occupy its own masked region if two separate editable regions are visible. Do not merge them into one large object. Do not create extra plants outside the masked areas.

[Placement]
Use only the server-selected masked regions.

[Rank Behavior]
Together, the two objects should create a richer English garden feel through color, bloom density, and natural layering.
```

## A ランク inpainting

A は 1 回の inpainting で、花・低木・小さな花木を 1 個追加する。

対象候補は AA と同じ。

```text
{COMMON_INPAINTING_CONSTRAINT}

[Object Request]
Add exactly one {object_label}. The object key is {object_key}. Do not choose a different object type.

This should be a charming flowering accent characteristic of a classic English garden. It should be modest in size, full of blooms, and visually soft. Blend it naturally with nearby lawn and plants while keeping every unmasked element unchanged.

[Placement]
Use the server-selected masked region as the only placement area.

[Rank Behavior]
Rank A should feel like a pleasant daily improvement: noticeable, colorful, and garden-like, but not a landmark.
```

## B ランク inpainting

B は 1 回の inpainting で、自然な小型植栽を 1 個追加する。

対象候補:

| key | object_label |
| --- | --- |
| perennial_plant | Perennial Plant |
| small_wildflowers | Small Wildflowers |
| fern | Fern |
| herb_bush | Herb Bush |
| low_shrub | Low Shrub |

```text
{COMMON_INPAINTING_CONSTRAINT}

[Object Request]
Add exactly one {object_label}. The object key is {object_key}. Do not choose a different object type.

This should be a quiet natural garden element that improves texture and greenery without becoming a focal point. Keep it low to medium height, organic, and naturally clustered with surrounding lawn or plants when possible.

[Placement]
Use the server-selected masked region as the only placement area.

[Rank Behavior]
Rank B should subtly increase density and natural garden texture.
```

## C ランク inpainting

C は旧プロンプトのような夜化ではなく、テーマ設計に合わせて小さな草・クローバー・若芽を追加する。

対象候補:

| key | object_label |
| --- | --- |
| short_grass | Short Grass |
| clover_patch | Clover Patch |
| tiny_sprouts | Tiny Sprouts |

```text
{COMMON_INPAINTING_CONSTRAINT}

[Object Request]
Add exactly one small patch of {object_label}. The object key is {object_key}. Do not choose a different object type.

This should be a very small, low, natural lawn detail. It must not look like a decorative focal object. Keep it subtle, close to the ground, and consistent with the existing grass texture.

[Placement]
Use the server-selected masked region as the only placement area.

[Rank Behavior]
Rank C should create a minimal but visible sign of growth: tiny greenery, soft texture, and gentle natural variation.
```

## 失敗しやすい出力

以下が出た場合はプロンプトまたはマスクを調整する。

- unmasked area が再描画される
- 石畳の上にオブジェクトの footprint が乗る
- 土台外や背景上にオブジェクトが生成される
- 既存オブジェクトが移動・変形・削除される
- 道や芝生テクスチャがぼやける
- ランクより大きすぎる、または小さすぎる
- 英国庭園らしさよりもファンタジー・遊園地・公園風になる
- C ランクが花壇や低木のように大きくなる

## 検証シナリオ

```text
1. 初期状態を生成
2. S 用マスクでランドマークを 1 個追加
3. B 用マスクで小型植栽を 1 個追加
4. A 用マスクで花・低木を 1 個追加
5. AA 用に A 相当の inpainting を 2 回実行
6. C 用マスクで小さな草・クローバー・若芽を 1 個追加
```

## 評価観点

```text
Preservation:
- Existing unmasked objects and textures are unchanged.

Placement:
- New object appears only in the mask.
- Footprint is on lawn.
- Path and foundation edge are clear.

Style:
- 45-degree isometric view is preserved.
- PBR miniature cartoon style is consistent.
- Lighting and shadows match.

Theme:
- English garden density increases over time.
- Objects feel naturally clustered, not randomly scattered.

Rank:
- S feels landmark-like.
- AA/A feel floral and decorative.
- B feels natural and textural.
- C feels subtle and low to the ground.
```
