# SlumberGarden 画像生成プロンプト試行

## 背景
SlumberGardenサービスの中核を成す、画像生成プロンプトの試行を行う

## 前提条件
- 使用モデル：nano banana pro
- 環境：Google AI Studio Playground
- パラメータ：Temperature 1 / Aspect ratio 1:1 / Resolution 1K
- その他パラメータ含むCode
<details>
<summary>Code</summary>

```Python
# To run this code you need to install the following dependencies:
# pip install google-genai

import mimetypes
import os
from google import genai
from google.genai import types


def save_binary_file(file_name, data):
    f = open(file_name, "wb")
    f.write(data)
    f.close()
    print(f"File saved to to: {file_name}")


def generate():
    client = genai.Client(
        api_key=os.environ.get("GEMINI_API_KEY"),
    )

    model = "gemini-3-pro-image-preview"
    contents = [
        types.Content(
            role="user",
            parts=[
                types.Part.from_text(text="""INSERT_INPUT_HERE"""),
            ],
        ),
    ]
    generate_content_config = types.GenerateContentConfig(
        image_config = types.ImageConfig(
            aspect_ratio="1:1",
            image_size="1K",
            person_generation="",
        ),
        response_modalities=[
            "IMAGE",
            "TEXT",
        ],
    )

    file_index = 0
    for chunk in client.models.generate_content_stream(
        model=model,
        contents=contents,
        config=generate_content_config,
    ):
        if (
            chunk.parts is None
        ):
            continue
        if chunk.parts[0].inline_data and chunk.parts[0].inline_data.data:
            file_name = f"ENTER_FILE_NAME_{file_index}"
            file_index += 1
            inline_data = chunk.parts[0].inline_data
            data_buffer = inline_data.data
            file_extension = mimetypes.guess_extension(inline_data.mime_type)
            save_binary_file(f"{file_name}{file_extension}", data_buffer)
        else:
            print(chunk.text)

if __name__ == "__main__":
    generate()
```
</details>

## シナリオ
|No|シナリオ|
|---|---|
|1|初期状態|
|2|初期状態+Landmark(S)|
|3|初期状態+Decor(A)|
|4|初期状態+Nature(B)|
|5|初期状態+Rest(C)|
|6|S,A,B,Cからランダムに繰り返す|

## 1. 初期状態
### パターン1：基本
#### プロンプト
```
A square format (1:1 aspect ratio) composition. A fixed 45° top-down isometric view centered precisely on a large, empty square lawn foundation that fills the majority of the frame. The surface is a vast, uniform expanse of manicured green turf. The texture is dense and short-cropped, suggesting a lush, healthy lawn at a miniature scale without over-emphasizing individual large grass blades, creating a cohesive organic pattern. It shows a thick cross-section of rich soil along its edges, firmly anchored to the ground plane. Soft, refined textures with realistic PBR materials and gentle morning lighting fitting for a high-quality miniature 3D cartoon scene. The background is a clean, soft pastel sky blue uniform void. No text, no UI elements.
```
#### 画像
![](image_generation/初期状態_試行1.jpeg)
#### 所感
- 見切れている
- 背景が非統一

### パターン2：マージン確保, 天候追加
#### プロンプト
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square lawn foundation centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a neat, dense, short-cropped green turf with a cohesive organic pattern. The edges show a thick cross-section of rich soil, firmly anchored to the ground plane.

Weather elements are creatively integrated into the garden landscape, establishing a dynamic interaction between the large lawn foundation and atmospheric conditions, creating an immersive weather ambiance.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行2.jpeg)
#### 所感
- 芝生以外の要素が含まれている
  - 天候の記述は消すべきか
- いらない地面が生成されている（下の記述が影響していそう）
  - The edges show a thick cross-section of rich soil, firmly anchored to the ground plane.

### パターン3：テクスチャ調整
#### プロンプト
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square lawn foundation centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a neat, dense, short-cropped green turf with a cohesive organic pattern. The edges show a cross-section of rich soil.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行3.jpeg)
#### 所感
- 芝生の模様がきもい
  - with a cohesive organic pattern は不要か

### パターン4：芝生型 完成版
#### プロンプト
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square lawn foundation centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a neat, dense, short-cropped green turf. The edges show a cross-section of rich soil.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行4.jpeg)
#### 所感
- これが良さそう
- 追記：初期状態から庭のジャンルを決めておくべき
- 追記：道が最初からあったほうが良い。後から引くと整合性維持難しい

### パターン5：イングリッシュガーデン風, 基本
#### プロンプト
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square foundation for an English garden centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a combination of prepared earth ready for planting, with winding gravel pathways sketched out and patches of initial ground cover. The edges show a cross-section of layered soil and gravel.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行5.jpeg)
#### 所感
- 初期の地被植物は不要か

### パターン6：イングリッシュガーデン風, 植物削除
#### プロンプト
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square foundation for an English garden centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a combination of prepared earth ready for planting, with winding gravel pathways sketched out. The edges show a cross-section of layered soil and gravel.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行6_1.jpeg)
![](image_generation/初期状態_試行6_2.jpeg)
![](image_generation/初期状態_試行6_3.jpeg)
![](image_generation/初期状態_試行6_4.jpeg)
#### 所感
- これが良さそう
- 追記：一本道でよい

### パターン7：イングリッシュガーデン風, 一本道
#### プロンプト
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square foundation for an English garden centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a combination of prepared earth ready for planting, with a single, continuous winding gravel pathway sketched out, ensuring no branches or forks. The edges show a cross-section of layered soil and gravel.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行7.jpeg)
#### 所感
- 曲がりすぎか
  - 適度に曲がった砂利道という表現に変更
- 道は石畳が良い
- 周りは土ではなく芝生が良い

### パターン8：イングリッシュガーデン風 完成版
#### プロンプト
```
Generate a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene.

[Strict Constraint]
Maintain a precise isometric perspective. The composition must include a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

[Style & Scale]
Highlight a large, square foundation for an English garden centered in the composition. The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. The overall visual style is fresh, soothing, and minimalistic.

[Object Detail]
This foundation serves as the expansive master base for a future miniature garden but is currently empty of objects.
- The main surface area, apart from the path, is covered in a neatly maintained, short green lawn.
- A single, continuous, and gently curving stone paved pathway is sketched out across the lawn, ensuring there are no branches or forks.
- The edges of the foundation show a cross-section of soil.

[Final Output]
Use a soft, solid-colored background that highlights the main content. No text, no UI elements, no labels.
```
#### 画像
![](image_generation/初期状態_試行8.jpeg)
#### 所感
- これが良いか

## 2. 初期状態+Landmark(S)
### パターン1：基本
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one large, luxurious landmark suitable for a classic English garden (e.g., an ornate stone gazebo, a grand fountain, or a rose arch). This must be placed naturally on the existing soil/gravel without overlapping existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行6_1.jpeg)
#### 出力画像
![](image_generation/初期状態+S_試行1.jpeg)
#### 所感
- 良さそう

### パターン2：オブジェクト例削除
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one large, luxurious landmark that serves as a signature focal point for a classic English garden. This must be placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+S_試行2.jpeg)
#### 所感
- 良さそう
- 具体的なオブジェクト例を削除しても東屋になったのは不思議

## 3. 初期状態+Decor(A)
### パターン1：基本
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one charming decorative element suitable for a classic English garden (such as a rustic wooden garden bench, a cluster of terracotta pots planted with flowers, a small section of brick pathway, or a colorful mixed flower border). This object should feel human-scaled and inviting, placed naturally on the existing soil or gravel pathways without overlapping existing items.

[Final Output]
Ensure the new accent object casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行6_1.jpeg)
#### 出力画像
![](image_generation/初期状態+A_試行1.jpeg)
#### 所感
- ベンチのサイズが大きすぎる
  - 入力画像を変えて再度実施

### パターン2 (パターン1 同一プロンプト, 別入力画像)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one charming decorative element suitable for a classic English garden (such as a rustic wooden garden bench, a cluster of terracotta pots planted with flowers, a small section of brick pathway, or a colorful mixed flower border). This object should feel human-scaled and inviting, placed naturally on the existing soil or gravel pathways without overlapping existing items.

[Final Output]
Ensure the new accent object casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行6_4.jpeg)
#### 出力画像
![](image_generation/初期状態+A_試行2.jpeg)
#### 所感
- ベンチが大きい
- 広いスペースがあると大きいオブジェクトを置く傾向？

### パターン3：オブジェクト例削除
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one charming decorative element that serves as a delightful accent for a classic English garden. This object should feel human-scaled and inviting, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new accent object casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+A_試行3.jpeg)
#### 所感
- これが良いか
- 追記：装飾要素は控えめなサイズ感が良い

### パターン4：サイズ感控えめ
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, charming decorative element that serves as a delightful accent for a classic English garden. This object should be of a modest scale and inviting, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new accent object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+A_試行4.jpeg)
#### 所感
- これが良いか
- 追記：花や低木が良い

### パターン5：花や低木
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, flowering plant or a small flowering tree that serves as a delightful accent characteristic of a classic English garden. This botanical feature should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+A_試行5.jpeg)
#### 所感
- これが良いか

## 4. 初期状態+Nature(B)
### パターン1：基本
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one subtle, organic detail suitable for a classic English garden (such as a cluster of mossy stones, wild herbs, small ferns, or a tiny rain puddle on the soil). This object should be a quiet, natural detail that enhances the garden's texture without being a major focal point, placed naturally on the existing soil or gravel pathways without overlapping existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行6_1.jpeg)
#### 出力画像
![](image_generation/初期状態+B_試行1.jpeg)
#### 所感
- 良さそう
- サイズ感もイメージ通り

### パターン2：オブジェクト例削除, ライティング昼指定
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one subtle, organic detail suitable for a classic English garden (such as a cluster of mossy stones, wild herbs, small ferns, or a tiny rain puddle on the soil). This object should be a quiet, natural detail that enhances the garden's texture without being a major focal point, placed naturally on the existing soil or gravel pathways without overlapping existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+B_試行2.jpeg)
#### 所感
- 良さそう

### パターン3：宿根草
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+B_試行3.jpeg)
#### 所感
- 良さそう

## 5. 初期状態+Rest(C)
### パターン1：基本
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, modify ONLY the atmospheric ambiance of the garden without adding any new physical objects.

[Strict Constraint]
DO NOT add, remove, or move any physical objects, plants, or structures. You must strictly preserve the existing layout and all garden elements exactly as they appear in the input image.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials.

[Ambiance Detail]
Intelligently shift the visual mood to reflect a subtle change in "garden atmosphere" (e.g., a soft morning mist, the glistening effect of fresh night dew on the ground and leaves, a gentle moonlight glow, or a warm golden-hour sunset light). The change should feel like a "filter" or "lighting shift" that enhances the emotional feel of the existing scene.

[Final Output]
Ensure the new lighting or atmospheric effect interacts realistically with the existing PBR materials (e.g., soft reflections on wet surfaces or diffused light through fog). The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行6_1.jpeg)
#### 出力画像
![](image_generation/初期状態+C_試行1.jpeg)
#### 所感
- 良さそう

### パターン2：ライティング夜指定
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, modify ONLY the atmospheric ambiance of the garden to depict a nighttime scene, without adding any new physical objects.

[Strict Constraint]
DO NOT add, remove, move, or alter any physical objects, plants, or structures. You must strictly preserve the existing layout and all garden elements exactly as they appear in the input image. All existing items must remain in their exact original positions.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, and realistic PBR materials.

[Ambiance Detail]
Shift the visual mood to a tranquil nighttime atmosphere. The scene should be illuminated by soft, cool-toned moonlight, casting deeper, realistic shadows across the garden foundation. The overall color palette should shift to nocturnal blues and deep greens, enhancing the quiet, emotional feel of the existing scene without adding any physical light sources (like lamps).

[Final Output]
Ensure the new moonlight effect interacts realistically with the existing PBR materials (e.g., cool highlights on the stone paved pathway and a subtle nocturnal sheen on the lawn grass). The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態_試行8.jpeg)
#### 出力画像
![](image_generation/初期状態+C_試行2.jpeg)
#### 所感
- 良さそう

## 6. S,A,B,Cからランダムに繰り返す
### パターン1：初期状態+B +A, 基本
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one charming decorative element suitable for a classic English garden (such as a rustic wooden garden bench, a cluster of terracotta pots planted with flowers, a small section of brick pathway, or a colorful mixed flower border). This object should feel human-scaled and inviting, placed naturally on the existing soil or gravel pathways without overlapping existing items.

[Final Output]
Ensure the new accent object casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+B_試行1.jpeg)
#### 出力画像
![](image_generation/初期状態+B+A.jpeg)
#### 所感
- 入力画像との整合性はとれている
- スペースが広いことでむりやりベンチを置いている
  - オブジェクトの例は消したほうが良いか

### パターン2：初期状態+B+A +S, 基本
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, or alter any elements already present. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one large, luxurious landmark suitable for a classic English garden (e.g., an ornate stone gazebo, a grand fountain, or a rose arch). This must be placed naturally on the existing soil/gravel without overlapping existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+B+A.jpeg)
#### 出力画像
![](image_generation/初期状態+B+A+S.jpeg)
#### 所感
- オブジェクトの位置が変わっている
- オブジェクトの編集はされていない
- 移動を禁止する明確な指示を加えるべき

### パターン3：初期状態+B+A +S, オブジェクト移動禁止
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and gentle, lifelike lighting.

[Object Detail]
Intelligently generate one large, luxurious landmark suitable for a classic English garden (e.g., an ornate stone gazebo, a grand fountain, or a rose arch). This must be placed naturally on the existing soil/gravel without overlapping or shifting existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the original environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+B+A.jpeg)
#### 出力画像
![](image_generation/初期状態+B+A+S_試行2.jpeg)
#### 所感
- オブジェクトの位置も含めて整合性が取れている
- 毎回生成するオブジェクトが同一になっている
  - 例を示す記述は消して、庭のジャンルからAIに自由に生成させてみる
- 道が占める面積が広い
  - 一本道に限定して、オブジェクトを置くスペースを確保する

### パターン4：初期状態+B+A+S +C, 
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, modify ONLY the atmospheric ambiance of the garden without adding any new physical objects.

[Strict Constraint]
DO NOT add, remove, move, or alter any physical objects, plants, or structures. You must strictly preserve the existing layout and all garden elements exactly as they appear in the input image. All existing items must remain in their exact original positions.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials.

[Ambiance Detail]
Intelligently shift the visual mood to reflect a subtle change in "garden atmosphere" (e.g., a soft morning mist, the glistening effect of fresh night dew on the ground and leaves, a gentle moonlight glow, or a warm golden-hour sunset light). The change should feel like a "filter" or "lighting shift" that enhances the emotional feel of the existing scene without shifting any physical components.

[Final Output]
Ensure the new lighting or atmospheric effect interacts realistically with the existing PBR materials (e.g., soft reflections on wet surfaces or diffused light through fog). The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+B+A+S_試行2.jpeg)
#### 出力画像
![](image_generation/.jpeg)
#### 所感

### パターン5：初期状態+S +S
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one large, luxurious landmark that serves as a signature focal point for a classic English garden. This must be placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S_試行2.jpeg)
#### 出力画像
![](image_generation/初期状態+S+S.jpeg)
#### 所感

### パターン6：初期状態+S+S +S
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one large, luxurious landmark that serves as a signature focal point for a classic English garden. This must be placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+S.jpeg)
#### 出力画像
![](image_generation/初期状態+S+S+S.jpeg)
#### 所感

### パターン7：初期状態+S+S+S +S
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one large, luxurious landmark that serves as a signature focal point for a classic English garden. This must be placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+S+S.jpeg)
#### 出力画像
![](image_generation/初期状態+S+S+S+S.jpeg)
#### 所感
- 東屋の位置をずらした
  - スペースが少なくなったことが原因か

### パターン8：初期状態+S +B
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one subtle, organic detail suitable for a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture without being a major focal point, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S_試行2.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B.jpeg)
#### 所感

### パターン9：初期状態+S+B +B
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one subtle, organic detail suitable for a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture without being a major focal point, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+B.jpeg)
#### 所感
- なんかきのこ生えたw

### パターン10：初期状態+S+B+B +A
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, charming decorative element that serves as a delightful accent for a classic English garden. This object should be of a modest scale and inviting, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new accent object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+B.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+B+A.jpeg)
#### 所感

### パターン11：初期状態+S+B+B+A +B
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one subtle, organic detail suitable for a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture without being a major focal point, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+B+A.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+B+A+B.jpeg)
#### 所感

### パターン12：初期状態+S+B+B+A+B +B
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty space.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one subtle, organic detail suitable for a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture without being a major focal point, placed naturally on the existing lawn or stone paved pathway without overlapping or shifting existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+B+A+B.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+B+A+B+B.jpeg)
#### 所感
- 道の上に置かれた
  - 道の上に置くことを明確に禁止するほうがよさそう

### パターン13：初期状態+S +B (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S_試行2.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B_試行2.jpeg)
#### 所感

### パターン14：初期状態+S+B +A (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, flowering plant or a small flowering tree that serves as a delightful accent characteristic of a classic English garden. This botanical feature should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B_試行2.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+A.jpeg)
#### 所感

### パターン15：初期状態+S+B+A +B (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+A.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+A+B.jpeg)
#### 所感

### パターン16：初期状態+S+B+A+B +C (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, modify ONLY the atmospheric ambiance of the garden to depict a nighttime scene, without adding any new physical objects.

[Strict Constraint]
DO NOT add, remove, move, or alter any physical objects, plants, or structures. You must strictly preserve the existing layout and all garden elements exactly as they appear in the input image. All existing items must remain in their exact original positions.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, and realistic PBR materials.

[Ambiance Detail]
Shift the visual mood to a tranquil nighttime atmosphere. The scene should be illuminated by soft, cool-toned moonlight, casting deeper, realistic shadows across the garden foundation. The overall color palette should shift to nocturnal blues and deep greens, enhancing the quiet, emotional feel of the existing scene without adding any physical light sources (like lamps).

[Final Output]
Ensure the new moonlight effect interacts realistically with the existing PBR materials (e.g., cool highlights on the stone paved pathway and a subtle nocturnal sheen on the lawn grass). The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+A+B.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+A+B+C.jpeg)
#### 所感

### パターン17：初期状態+S+B+A+B +A (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, flowering plant or a small flowering tree that serves as a delightful accent characteristic of a classic English garden. This botanical feature should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+A+B.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+A+B+A.jpeg)
#### 所感

### パターン18：初期状態+S+B+A+B+A +B (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+A+B+A.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+A+B+A+B.jpeg)
#### 所感

### パターン19：初期状態+S+B+A+B+A+B +A (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, flowering plant or a small flowering tree that serves as a delightful accent characteristic of a classic English garden. This botanical feature should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+A+B+A+B.jpeg)
#### 出力画像
![](image_generation/初期状態+S+B+A+B+A+B+A.jpeg)
#### 所感
- オブジェクトが入れ替わっている
  - 許容する？
- 画質の劣化
  - 出力を2Kにする

### パターン15：初期状態+S+B+A +B (A:花や木, B:宿根草)
#### プロンプト
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```
#### 入力画像
![](image_generation/初期状態+S+B+B.jpeg)
#### 出力画像
![](image_generation/.jpeg)
#### 所感

## メモ
S
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one large, luxurious landmark that serves as a signature focal point for a classic English garden. This must be placed naturally only on the existing lawn, ensuring the stone paved pathway remains completely clear and unobstructed. Do not overlap or shift existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

A
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, flowering plant or a small flowering tree that serves as a delightful accent characteristic of a classic English garden. This botanical feature should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

B
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

C
```
Based on the provided isometric miniature 3D cartoon scene, modify ONLY the atmospheric ambiance of the garden to depict a nighttime scene, without adding any new physical objects.

[Strict Constraint]
DO NOT add, remove, move, or alter any physical objects, plants, or structures. You must strictly preserve the existing layout and all garden elements exactly as they appear in the input image. All existing items must remain in their exact original positions.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, and realistic PBR materials.

[Ambiance Detail]
Shift the visual mood to a tranquil nighttime atmosphere. The scene should be illuminated by soft, cool-toned moonlight, casting deeper, realistic shadows across the garden foundation. The overall color palette should shift to nocturnal blues and deep greens, enhancing the quiet, emotional feel of the existing scene without adding any physical light sources (like lamps).

[Final Output]
Ensure the new moonlight effect interacts realistically with the existing PBR materials (e.g., cool highlights on the stone paved pathway and a subtle nocturnal sheen on the lawn grass). The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

初期状態
```
Present a clear, 45° top-down view of a square format (1:1 aspect ratio) isometric miniature 3D cartoon scene, highlighting a large, square foundation for an English garden centered in the composition to showcase precise and delicate modeling. The composition includes a comfortable margin of background space around all four sides, ensuring the complete object is visible and not cut off by the canvas borders.

The scene features soft, refined textures with realistic PBR materials and gentle, lifelike lighting and shadow effects. This foundation serves as the expansive master base for a future miniature garden (scaled to eventually hold many objects like trees and fountains), but is currently empty. The surface is a combination of prepared earth ready for planting, with a single, continuous winding gravel pathway sketched out, ensuring no branches or forks. The edges show a cross-section of layered soil and gravel.

Use a clean, unified composition with minimalistic aesthetics and a soft, solid-colored background that highlights the main content. The overall visual style is fresh and soothing. No text, no UI elements, no labels.
```