# SlumberGarden 画像生成プロンプト試行

## 背景
SlumberGardenサービスの中核を成す、画像生成プロンプトの試行を行う

## 前提条件
- 使用モデル：nano banana pro
- 環境：Google AI Studio Playground
- パラメータ：Temperature 1 / Aspect ratio 1:1 / Resolution 4K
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
            image_size="4K",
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


## プロンプト2

### S
```
Based on the provided isometric miniature 3D cartoon scene, add a single, prominent Grand Landmark feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway. It is strictly prohibited to place any objects outside the foundation or base of the scene. Actively fill empty gaps between existing objects, aiming for objects to lightly touch or come into slight contact with one another.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one large, luxurious landmark that serves as a signature focal point for a classic English garden. This must be placed naturally only on the existing lawn, ensuring the stone paved pathway remains completely clear and unobstructed. Do not overlap or shift existing items.

[Final Output]
Ensure the new landmark casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

### AA
```
Based on the provided isometric miniature 3D cartoon scene, add two "Charming Accent" features into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new objects must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway. It is strictly prohibited to place any objects outside the foundation or base of the scene. Actively fill empty gaps between existing objects, aiming for objects to lightly touch or come into slight contact with one another.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate two modestly sized, flowering plants or small flowering trees that serve as delightful accents characteristic of a classic English garden. These botanical features should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering objects cast realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

### A
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Charming Accent" feature into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway. It is strictly prohibited to place any objects outside the foundation or base of the scene. Actively fill empty gaps between existing objects, aiming for objects to lightly touch or come into slight contact with one another.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one modestly sized, flowering plant or a small flowering tree that serves as a delightful accent characteristic of a classic English garden. This botanical feature should be of a modest scale, full of blooms, and placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new flowering object casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

### B
```
Based on the provided isometric miniature 3D cartoon scene, add a single "Natural Element" into the garden.

[Strict Constraint]
You must strictly preserve and maintain all existing objects, textures, and ground details from the input image. Do not modify, remove, move, or alter any elements already present. All existing items must remain in their exact original positions. The new object must be added only to the available empty lawn space; do not place any objects on or over the stone paved pathway. It is strictly prohibited to place any objects outside the foundation or base of the scene. Actively fill empty gaps between existing objects, aiming for objects to lightly touch or come into slight contact with one another.

[Style & Scale]
The scene must strictly maintain its established style: a clear 45° top-down view, a square format (1:1 aspect ratio), and delicate isometric 3D modeling. Use soft, refined textures, realistic PBR materials, and bright, clear daytime lighting suggesting warm sunlight.

[Object Detail]
Intelligently generate one perennial plant (herbaceous perennial) characteristic of a classic English garden. This object should be a quiet, natural detail that enhances the garden's texture and greenery without being a major focal point, placed naturally only on the existing lawn. Do not overlap or shift existing items.

[Final Output]
Ensure the new natural element casts realistic shadows that match the daytime environment's lighting. The background margin and the overall scale must remain completely consistent. No text, no UI elements.
```

### C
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

### 初期状態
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

## AA6S
![alt text](<image_generation/Generated Image April 25, 2026 - 11_53AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_00PM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_02PM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_04PM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_06PM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_08PM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_10PM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 12_12PM.jpg>)

## プロンプト1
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

## A6+S
![alt text](<image_generation/Generated Image April 25, 2026 - 10_35AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_38AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_40AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_41AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_42AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_44AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_46AM.jpg>)
![alt text](<image_generation/Generated Image April 25, 2026 - 10_48AM.jpg>)