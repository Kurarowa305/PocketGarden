globalThis.GardenData = {
  "version": 5,
  "theme": "初夏の英国コテージガーデン",
  "scores": {
    "gussuri": 6,
    "suyasuya": 4,
    "missing": 4
  },
  "planting": {
    "gussuri": 52,
    "suyasuya": 40,
    "missing": 40
  },
  "plants": [
    {
      "id": "yew",
      "name": "イチイ",
      "model": "Taxus baccata",
      "start": "木本苗",
      "zone": "外周",
      "kind": "evergreen",
      "thresholds": [
        0,
        5,
        12,
        22
      ],
      "stages": [
        "苗木",
        "新梢が伸びる",
        "枝葉が密になる",
        "生垣の樹形"
      ],
      "note": "多年性の常緑木本。苗木の枝葉が育つ過程を扱う。刈り込みは樹形を整える管理操作。",
      "source": "https://www.rhs.org.uk/plants/yew",
      "height": 0.95
    },
    {
      "id": "boxwood",
      "name": "ツゲ",
      "model": "Buxus sempervirens",
      "start": "木本苗",
      "zone": "入口左右",
      "kind": "evergreen",
      "thresholds": [
        0,
        6,
        14,
        24
      ],
      "stages": [
        "苗木",
        "枝が増える",
        "葉が密になる",
        "球形に整った株"
      ],
      "note": "生育の遅い常緑低木。球形への変化には整枝の表現を含める。",
      "source": "https://edis.ifas.ufl.edu/publication/FP080/pdf",
      "height": 0.75
    },
    {
      "id": "delphinium",
      "name": "デルフィニウム",
      "model": "Delphinium・宿根系園芸品種",
      "start": "宿根草苗",
      "zone": "花壇後方",
      "kind": "spike",
      "thresholds": [
        0,
        3,
        7,
        12,
        18
      ],
      "stages": [
        "若い株",
        "葉が広がる",
        "花茎が伸びる",
        "つぼみ",
        "花穂が咲く"
      ],
      "note": "宿根草の芽吹きから初夏の花穂まで。冬には地上部が枯れる性質を持つ。",
      "source": "https://www.rhs.org.uk/plants/delphinium/perennial/growing-guide",
      "height": 1.1
    },
    {
      "id": "foxglove",
      "name": "ジギタリス",
      "model": "Digitalis purpurea",
      "start": "前年育成の苗",
      "zone": "花壇後方",
      "kind": "spike",
      "thresholds": [
        0,
        5,
        10,
        14,
        18,
        23
      ],
      "stages": [
        "ロゼット苗",
        "ロゼットが充実",
        "抽だい",
        "つぼみ",
        "下部から開花",
        "花穂が充実"
      ],
      "note": "通常は初年にロゼット、翌年に開花する二年草。PoCは前年育成苗からの季節を圧縮する。",
      "source": "https://www.woodlandtrust.org.uk/trees-woods-and-wildlife/plants/wild-flowers/foxglove/",
      "height": 1.05
    },
    {
      "id": "salvia",
      "name": "サルビア",
      "model": "Salvia nemorosaを想定",
      "start": "宿根草苗",
      "zone": "花壇中段",
      "kind": "spike",
      "thresholds": [
        0,
        3,
        6,
        10,
        16
      ],
      "stages": [
        "若い株",
        "分枝",
        "花穂が伸びる",
        "つぼみ",
        "開花"
      ],
      "note": "宿根性サルビアの春の生育と花穂の形成をモデル化する。",
      "source": "https://www.rhs.org.uk/plants/salvia/growing-guide",
      "height": 0.7
    },
    {
      "id": "nepeta",
      "name": "ネペタ",
      "model": "Nepeta × faasseniiを想定",
      "start": "宿根草苗",
      "zone": "園路沿い",
      "kind": "flower",
      "thresholds": [
        0,
        2,
        5,
        9,
        14
      ],
      "stages": [
        "若い株",
        "葉が広がる",
        "分枝",
        "つぼみ",
        "開花"
      ],
      "note": "多年草の株の広がりと花の形成を段階化する。",
      "source": "https://www.rhs.org.uk/plants/nepeta",
      "height": 0.58
    },
    {
      "id": "geranium",
      "name": "宿根フウロ",
      "model": "Geranium・耐寒性園芸品種",
      "start": "宿根草苗",
      "zone": "花壇前縁",
      "kind": "flower",
      "thresholds": [
        0,
        3,
        6,
        10,
        16
      ],
      "stages": [
        "若い株",
        "葉が広がる",
        "株が充実",
        "つぼみ",
        "開花"
      ],
      "note": "耐寒性の多年草。葉の展開から花の形成へ進む。",
      "source": "https://www.rhs.org.uk/plants/geranium/growing-guide",
      "height": 0.58
    },
    {
      "id": "alchemilla",
      "name": "アルケミラ",
      "model": "Alchemilla mollis",
      "start": "宿根草苗",
      "zone": "花壇前縁",
      "kind": "flower",
      "thresholds": [
        0,
        2,
        5,
        9,
        14
      ],
      "stages": [
        "若い株",
        "丸い葉が展開",
        "株が広がる",
        "花茎",
        "黄緑の花"
      ],
      "note": "長命な多年草。葉のまとまりと小さな花の集まりを表現する。",
      "source": "https://www.rhs.org.uk/plants/alchemilla/growing-guide",
      "height": 0.5
    },
    {
      "id": "orlaya",
      "name": "オルレア",
      "model": "Orlaya grandiflora",
      "start": "種",
      "zone": "花壇中段",
      "kind": "annual",
      "thresholds": [
        0,
        2,
        5,
        8,
        12,
        16
      ],
      "stages": [
        "種まき",
        "双葉",
        "本葉",
        "分枝・花茎",
        "つぼみ",
        "白い花"
      ],
      "note": "一年草。発芽から開花する一生の前半を圧縮して表現する。",
      "source": "https://powo.science.kew.org/taxon/urn%3Alsid%3Aipni.org%3Anames%3A845513-1/general-information",
      "height": 0.7
    },
    {
      "id": "rose",
      "name": "シュラブローズ",
      "model": "Rosa・シュラブ系園芸品種",
      "start": "育成済みの苗木",
      "zone": "奥左",
      "kind": "shrub",
      "thresholds": [
        0,
        4,
        9,
        14,
        20
      ],
      "stages": [
        "苗木",
        "新葉",
        "枝葉が充実",
        "つぼみ",
        "開花"
      ],
      "note": "木本の育成済み苗から新葉、花芽、開花へ進む。品種による開花習性の違いを持つ。",
      "source": "https://www.rhs.org.uk/plants/roses/shrub/pruning-guide",
      "height": 1.25
    },
    {
      "id": "mock",
      "name": "バイカウツギ",
      "model": "Philadelphus coronarius",
      "start": "育成済みの苗木",
      "zone": "奥右",
      "kind": "shrub",
      "thresholds": [
        0,
        5,
        11,
        16,
        22
      ],
      "stages": [
        "苗木",
        "新葉",
        "枝葉が充実",
        "つぼみ",
        "白い花"
      ],
      "note": "落葉低木。初夏に主な開花期があり、成熟した枝を含む苗からの変化を扱う。",
      "source": "https://www.rhs.org.uk/plants/philadelphus",
      "height": 1.3
    },
    {
      "id": "climber",
      "name": "つるバラ",
      "model": "Rosa・クライミング系園芸品種",
      "start": "育成済みの苗木",
      "zone": "アーチ両脚",
      "kind": "climber",
      "thresholds": [
        0,
        4,
        8,
        12,
        16,
        22
      ],
      "stages": [
        "苗木",
        "つるが伸びる",
        "支柱に誘引",
        "葉が茂る",
        "つぼみ",
        "開花"
      ],
      "note": "伸びた枝を支持物へ誘引する管理を含む。つるの伸長と花の形成を段階化する。",
      "source": "https://www.rhs.org.uk/plants/roses/climbing/growing-guide",
      "height": 1.8
    },
    {
      "id": "lawn",
      "name": "芝生",
      "model": "温帯の芝草混合を想定",
      "start": "発芽した芝草",
      "zone": "園路と外縁で囲まれた適地",
      "kind": "grass",
      "thresholds": [
        0,
        2,
        5,
        10
      ],
      "stages": [
        "発芽",
        "若葉が伸びる",
        "葉が広がる",
        "芝面がつながる"
      ],
      "note": "区画の全面に草の房を配置し、発芽後は葉の丈と被覆率が増す。",
      "source": "https://www.rhs.org.uk/lawns/growing-from-seed",
      "height": 0.2
    },
    {
      "id": "potted",
      "name": "鉢植えの白い草花",
      "model": "元シーンの模式的な白い草花（種は未指定）",
      "start": "苗",
      "zone": "目的地の脇の鉢2個",
      "kind": "flower",
      "thresholds": [
        0,
        3,
        7,
        12
      ],
      "stages": [
        "苗",
        "葉が茂る",
        "つぼみ",
        "開花"
      ],
      "height": 0.45
    },
    {
      "id": "lupin",
      "name": "ルピナス",
      "model": "Lupinus・宿根系園芸品種",
      "start": "宿根草苗",
      "zone": "花壇後方",
      "kind": "spike",
      "thresholds": [
        0,
        3,
        7,
        12,
        18
      ],
      "stages": [
        "掌状の葉",
        "葉が茂る",
        "花茎が伸びる",
        "つぼみ",
        "青紫の花穂"
      ],
      "note": "青紫の花を円錐状に密につける。",
      "height": 1.1
    },
    {
      "id": "sage",
      "name": "セージ",
      "model": "Salvia officinalis",
      "start": "発根苗",
      "zone": "花壇中段",
      "kind": "spike",
      "thresholds": [
        0,
        3,
        6,
        10,
        16
      ],
      "stages": [
        "挿し苗",
        "対生葉が増える",
        "分枝",
        "つぼみ",
        "淡紫の花"
      ],
      "note": "コモンセージを採用。灰緑の葉と淡紫の花を合わせる。",
      "height": 0.7
    },
    {
      "id": "vinca",
      "name": "ビンカ",
      "model": "Vinca minor",
      "start": "発根苗",
      "zone": "花壇前縁",
      "kind": "flower",
      "thresholds": [
        0,
        3,
        6,
        10,
        16
      ],
      "stages": [
        "発根苗",
        "つるが伸びる",
        "葉が広がる",
        "つぼみ",
        "青紫の花"
      ],
      "note": "地面に沿う茎に、風車形の花が点在する。",
      "height": 0.58
    },
    {
      "id": "ajuga",
      "name": "アジュガ",
      "model": "Ajuga reptans",
      "start": "宿根草苗",
      "zone": "園路沿い",
      "kind": "flower",
      "thresholds": [
        0,
        2,
        5,
        9,
        14
      ],
      "stages": [
        "ロゼット苗",
        "子株が広がる",
        "花穂が立つ",
        "つぼみ",
        "青紫の花"
      ],
      "note": "地際に広がる葉から短い花穂が立つ。",
      "height": 0.58
    },
    {
      "id": "lambsear",
      "name": "ラムズイヤー",
      "model": "Stachys byzantina",
      "start": "宿根草苗",
      "zone": "園路沿い",
      "kind": "flower",
      "thresholds": [
        0,
        2,
        5,
        9,
        14
      ],
      "stages": [
        "小さな葉株",
        "銀葉が増える",
        "葉株が広がる",
        "花茎が立つ",
        "淡紫の花"
      ],
      "note": "厚い銀葉を前縁にまとめ、花色は淡く抑える。",
      "height": 0.58
    },
    {
      "id": "jasmine",
      "name": "テイカカズラ",
      "model": "Trachelospermum asiaticum",
      "start": "発根苗",
      "zone": "アーチ両脚",
      "kind": "climber",
      "thresholds": [
        0,
        4,
        8,
        12,
        16,
        22
      ],
      "stages": [
        "発根苗",
        "つるが伸びる",
        "支柱に巻き付く",
        "アーチ上部に伸びる",
        "つぼみ",
        "白い花"
      ],
      "note": "左右の支柱に沿って巻き上がり、上部の曲線へ伸びる。",
      "height": 1.8
    },
    {
      "id": "peony",
      "name": "シャクヤク",
      "model": "Paeonia lactiflora",
      "start": "株分け苗",
      "zone": "奥左",
      "kind": "perennial",
      "thresholds": [
        0,
        4,
        9,
        14,
        20
      ],
      "stages": [
        "芽出し",
        "展葉",
        "茎葉が充実",
        "丸いつぼみ",
        "淡桃の八重花"
      ],
      "note": "株立ちの茎先に大輪の淡桃花をつける。",
      "height": 1.25
    },
    {
      "id": "lilac",
      "name": "ライラック",
      "model": "Syringa vulgaris・白花品種",
      "start": "育成済みの苗木",
      "zone": "奥右",
      "kind": "shrub",
      "thresholds": [
        0,
        5,
        11,
        16,
        22
      ],
      "stages": [
        "苗木",
        "葉が開く",
        "枝葉が充実",
        "花房のつぼみ",
        "白い花房"
      ],
      "note": "白花品種の円錐花序を、奥の明るい花色として使う。",
      "height": 1.3
    },
    {
      "id": "goldcrest",
      "name": "ゴールドクレスト",
      "model": "Cupressus macrocarpa ‘Goldcrest’",
      "start": "木本苗",
      "zone": "外周",
      "kind": "evergreen",
      "thresholds": [
        0,
        5,
        12,
        22
      ],
      "stages": [
        "苗木",
        "新梢が伸びる",
        "枝葉が密になる",
        "生け垣の樹形"
      ],
      "note": "低く整えた円錐形の株を連ね、黄緑の新梢を見せる。",
      "height": 0.95
    }
  ],
  "individualVariation": true,
  "layout": [
    {
      "id": "original-1",
      "species": "lawn",
      "x": 0,
      "y": -0.05,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-1.png",
        "rect": [
          363,
          434,
          294,
          201
        ]
      }
    },
    {
      "id": "original-2",
      "species": "yew",
      "x": -4.65,
      "y": 0.1,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-2.png",
        "rect": [
          257,
          343,
          55,
          76
        ]
      }
    },
    {
      "id": "original-3",
      "species": "yew",
      "x": -4.65,
      "y": 0.44999999999999996,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-3.png",
        "rect": [
          270,
          331,
          55,
          75
        ]
      }
    },
    {
      "id": "original-4",
      "species": "yew",
      "x": -4.65,
      "y": 0.7999999999999999,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-4.png",
        "rect": [
          283,
          318,
          55,
          76
        ]
      }
    },
    {
      "id": "original-5",
      "species": "yew",
      "x": -4.65,
      "y": 1.15,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-5.png",
        "rect": [
          296,
          306,
          56,
          76
        ]
      }
    },
    {
      "id": "original-6",
      "species": "yew",
      "x": -4.65,
      "y": 1.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-6.png",
        "rect": [
          309,
          294,
          56,
          75
        ]
      }
    },
    {
      "id": "original-7",
      "species": "yew",
      "x": -4.65,
      "y": 1.85,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-7.png",
        "rect": [
          322,
          282,
          56,
          75
        ]
      }
    },
    {
      "id": "original-8",
      "species": "yew",
      "x": -4.65,
      "y": 2.1999999999999997,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-8.png",
        "rect": [
          336,
          269,
          55,
          76
        ]
      }
    },
    {
      "id": "original-9",
      "species": "yew",
      "x": -4.65,
      "y": 2.55,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-9.png",
        "rect": [
          349,
          257,
          55,
          76
        ]
      }
    },
    {
      "id": "original-10",
      "species": "yew",
      "x": -4.65,
      "y": 2.9,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-10.png",
        "rect": [
          362,
          245,
          55,
          75
        ]
      }
    },
    {
      "id": "original-11",
      "species": "yew",
      "x": -4.65,
      "y": 3.25,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-11.png",
        "rect": [
          375,
          232,
          55,
          76
        ]
      }
    },
    {
      "id": "original-12",
      "species": "yew",
      "x": -4.65,
      "y": 3.6,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-12.png",
        "rect": [
          388,
          220,
          55,
          76
        ]
      }
    },
    {
      "id": "original-13",
      "species": "yew",
      "x": -4.65,
      "y": 3.9499999999999997,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-13.png",
        "rect": [
          401,
          208,
          55,
          75
        ]
      }
    },
    {
      "id": "original-14",
      "species": "yew",
      "x": -4.65,
      "y": 4.299999999999999,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-14.png",
        "rect": [
          414,
          196,
          55,
          75
        ]
      }
    },
    {
      "id": "original-15",
      "species": "yew",
      "x": -1.65,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-15.png",
        "rect": [
          574,
          255,
          47,
          84
        ]
      }
    },
    {
      "id": "original-16",
      "species": "yew",
      "x": -2.05,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-16.png",
        "rect": [
          554,
          245,
          47,
          83
        ]
      }
    },
    {
      "id": "original-17",
      "species": "yew",
      "x": -2.45,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-17.png",
        "rect": [
          534,
          234,
          48,
          84
        ]
      }
    },
    {
      "id": "original-18",
      "species": "yew",
      "x": -2.85,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-18.png",
        "rect": [
          514,
          224,
          48,
          83
        ]
      }
    },
    {
      "id": "original-19",
      "species": "yew",
      "x": -3.25,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-19.png",
        "rect": [
          495,
          213,
          47,
          83
        ]
      }
    },
    {
      "id": "original-20",
      "species": "yew",
      "x": -3.65,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-20.png",
        "rect": [
          475,
          203,
          47,
          83
        ]
      }
    },
    {
      "id": "original-21",
      "species": "yew",
      "x": -4.050000000000001,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-21.png",
        "rect": [
          455,
          192,
          47,
          83
        ]
      }
    },
    {
      "id": "original-22",
      "species": "yew",
      "x": -4.45,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-22.png",
        "rect": [
          435,
          182,
          47,
          83
        ]
      }
    },
    {
      "id": "original-23",
      "species": "yew",
      "x": 4.65,
      "y": 0.1,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-23.png",
        "rect": [
          718,
          588,
          56,
          75
        ]
      }
    },
    {
      "id": "original-24",
      "species": "yew",
      "x": 4.65,
      "y": 0.44999999999999996,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-24.png",
        "rect": [
          731,
          576,
          56,
          75
        ]
      }
    },
    {
      "id": "original-25",
      "species": "yew",
      "x": 4.65,
      "y": 0.7999999999999999,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-25.png",
        "rect": [
          744,
          563,
          56,
          76
        ]
      }
    },
    {
      "id": "original-26",
      "species": "yew",
      "x": 4.65,
      "y": 1.15,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-26.png",
        "rect": [
          757,
          551,
          56,
          76
        ]
      }
    },
    {
      "id": "original-27",
      "species": "yew",
      "x": 4.65,
      "y": 1.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-27.png",
        "rect": [
          770,
          539,
          56,
          75
        ]
      }
    },
    {
      "id": "original-28",
      "species": "yew",
      "x": 4.65,
      "y": 1.85,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-28.png",
        "rect": [
          783,
          526,
          56,
          76
        ]
      }
    },
    {
      "id": "original-29",
      "species": "yew",
      "x": 4.65,
      "y": 2.1999999999999997,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-29.png",
        "rect": [
          796,
          514,
          56,
          76
        ]
      }
    },
    {
      "id": "original-30",
      "species": "yew",
      "x": 4.65,
      "y": 2.55,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-30.png",
        "rect": [
          809,
          502,
          56,
          75
        ]
      }
    },
    {
      "id": "original-31",
      "species": "yew",
      "x": 4.65,
      "y": 2.9,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-31.png",
        "rect": [
          822,
          490,
          56,
          75
        ]
      }
    },
    {
      "id": "original-32",
      "species": "yew",
      "x": 4.65,
      "y": 3.25,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-32.png",
        "rect": [
          835,
          477,
          56,
          76
        ]
      }
    },
    {
      "id": "original-33",
      "species": "yew",
      "x": 4.65,
      "y": 3.6,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-33.png",
        "rect": [
          848,
          465,
          56,
          76
        ]
      }
    },
    {
      "id": "original-34",
      "species": "yew",
      "x": 4.65,
      "y": 3.9499999999999997,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-34.png",
        "rect": [
          861,
          453,
          56,
          75
        ]
      }
    },
    {
      "id": "original-35",
      "species": "yew",
      "x": 4.65,
      "y": 4.299999999999999,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-35.png",
        "rect": [
          874,
          440,
          57,
          76
        ]
      }
    },
    {
      "id": "original-36",
      "species": "yew",
      "x": 1.65,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-36.png",
        "rect": [
          738,
          342,
          47,
          83
        ]
      }
    },
    {
      "id": "original-37",
      "species": "yew",
      "x": 2.05,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-37.png",
        "rect": [
          758,
          353,
          47,
          83
        ]
      }
    },
    {
      "id": "original-38",
      "species": "yew",
      "x": 2.45,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-38.png",
        "rect": [
          778,
          363,
          47,
          84
        ]
      }
    },
    {
      "id": "original-39",
      "species": "yew",
      "x": 2.85,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-39.png",
        "rect": [
          797,
          374,
          48,
          83
        ]
      }
    },
    {
      "id": "original-40",
      "species": "yew",
      "x": 3.25,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-40.png",
        "rect": [
          817,
          384,
          48,
          84
        ]
      }
    },
    {
      "id": "original-41",
      "species": "yew",
      "x": 3.65,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-41.png",
        "rect": [
          837,
          395,
          47,
          83
        ]
      }
    },
    {
      "id": "original-42",
      "species": "yew",
      "x": 4.050000000000001,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-42.png",
        "rect": [
          857,
          405,
          47,
          84
        ]
      }
    },
    {
      "id": "original-43",
      "species": "yew",
      "x": 4.45,
      "y": 4.5,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-43.png",
        "rect": [
          877,
          416,
          47,
          83
        ]
      }
    },
    {
      "id": "original-44",
      "species": "nepeta",
      "x": -3.3988715376316296,
      "y": -4.004522080938864,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-44.png",
        "rect": [
          159,
          539,
          67,
          57
        ]
      }
    },
    {
      "id": "original-45",
      "species": "alchemilla",
      "x": -3.309834401832664,
      "y": -3.3207776222157084,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-45.png",
        "rect": [
          198,
          529,
          53,
          46
        ]
      }
    },
    {
      "id": "original-46",
      "species": "geranium",
      "x": -3.3320893978201314,
      "y": -2.787747884441984,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-46.png",
        "rect": [
          206,
          498,
          71,
          62
        ]
      }
    },
    {
      "id": "original-47",
      "species": "nepeta",
      "x": -3.3837334708200366,
      "y": -1.966740549554235,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-47.png",
        "rect": [
          243,
          474,
          62,
          52
        ]
      }
    },
    {
      "id": "original-48",
      "species": "alchemilla",
      "x": -3.2322582681576564,
      "y": -1.3320683376123144,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-48.png",
        "rect": [
          278,
          457,
          50,
          52
        ]
      }
    },
    {
      "id": "original-49",
      "species": "geranium",
      "x": -3.390794712179971,
      "y": -0.7070005158107141,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-49.png",
        "rect": [
          287,
          429,
          62,
          59
        ]
      }
    },
    {
      "id": "original-50",
      "species": "nepeta",
      "x": -3.305213496128382,
      "y": -0.09421338103329543,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-50.png",
        "rect": [
          314,
          403,
          56,
          57
        ]
      }
    },
    {
      "id": "original-51",
      "species": "alchemilla",
      "x": -3.2574177652127574,
      "y": 0.4366261828539677,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-51.png",
        "rect": [
          341,
          395,
          55,
          52
        ]
      }
    },
    {
      "id": "original-52",
      "species": "geranium",
      "x": -3.3907327037666706,
      "y": 1.1631014298045839,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-52.png",
        "rect": [
          350,
          364,
          74,
          48
        ]
      }
    },
    {
      "id": "original-53",
      "species": "nepeta",
      "x": -3.3503301040957645,
      "y": 1.7887603115263746,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-53.png",
        "rect": [
          386,
          335,
          65,
          64
        ]
      }
    },
    {
      "id": "original-54",
      "species": "alchemilla",
      "x": -3.2894425441266315,
      "y": 2.40001920601386,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-54.png",
        "rect": [
          410,
          326,
          55,
          50
        ]
      }
    },
    {
      "id": "original-55",
      "species": "geranium",
      "x": -3.381185964707723,
      "y": 3.0308744000139205,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-55.png",
        "rect": [
          420,
          292,
          68,
          57
        ]
      }
    },
    {
      "id": "original-56",
      "species": "salvia",
      "x": -3.7290970815789715,
      "y": -3.8852943468004804,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-56.png",
        "rect": [
          154,
          529,
          56,
          54
        ]
      }
    },
    {
      "id": "original-57",
      "species": "geranium",
      "x": -3.7170931317071347,
      "y": -3.3545390790488265,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-57.png",
        "rect": [
          168,
          508,
          67,
          58
        ]
      }
    },
    {
      "id": "original-58",
      "species": "salvia",
      "x": -3.769602224816677,
      "y": -2.660743921736633,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-58.png",
        "rect": [
          190,
          482,
          65,
          56
        ]
      }
    },
    {
      "id": "original-59",
      "species": "orlaya",
      "x": -3.717598918836525,
      "y": -2.1396717975484134,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-59.png",
        "rect": [
          211,
          453,
          64,
          69
        ]
      }
    },
    {
      "id": "original-60",
      "species": "salvia",
      "x": -3.8303663680465596,
      "y": -1.353810075119019,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-60.png",
        "rect": [
          241,
          438,
          65,
          54
        ]
      }
    },
    {
      "id": "original-61",
      "species": "geranium",
      "x": -3.7493552131031693,
      "y": -0.8791437944303153,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-61.png",
        "rect": [
          258,
          416,
          64,
          64
        ]
      }
    },
    {
      "id": "original-62",
      "species": "salvia",
      "x": -3.8800483291432015,
      "y": -0.1994807632979413,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-62.png",
        "rect": [
          283,
          391,
          58,
          55
        ]
      }
    },
    {
      "id": "original-63",
      "species": "orlaya",
      "x": -3.8677582567264985,
      "y": 0.3676014473085358,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-63.png",
        "rect": [
          303,
          371,
          68,
          58
        ]
      }
    },
    {
      "id": "original-64",
      "species": "salvia",
      "x": -3.741507025380994,
      "y": 1.0296356758742091,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-64.png",
        "rect": [
          339,
          349,
          57,
          61
        ]
      }
    },
    {
      "id": "original-65",
      "species": "geranium",
      "x": -3.750809830991705,
      "y": 1.6241206012701754,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-65.png",
        "rect": [
          348,
          333,
          61,
          57
        ]
      }
    },
    {
      "id": "original-66",
      "species": "salvia",
      "x": -3.7108955872580833,
      "y": 2.310059609104457,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-66.png",
        "rect": [
          381,
          304,
          63,
          63
        ]
      }
    },
    {
      "id": "original-67",
      "species": "orlaya",
      "x": -3.8255489972639647,
      "y": 2.895093970422937,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-67.png",
        "rect": [
          398,
          281,
          63,
          61
        ]
      }
    },
    {
      "id": "original-68",
      "species": "foxglove",
      "x": -4.313232981595528,
      "y": -3.9964814241314386,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-68.png",
        "rect": [
          122,
          494,
          50,
          79
        ]
      }
    },
    {
      "id": "original-69",
      "species": "delphinium",
      "x": -4.32635491474256,
      "y": -3.281028856659225,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-69.png",
        "rect": [
          152,
          457,
          54,
          89
        ]
      }
    },
    {
      "id": "original-70",
      "species": "delphinium",
      "x": -4.284615509440884,
      "y": -2.6914840468728847,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-70.png",
        "rect": [
          171,
          436,
          53,
          91
        ]
      }
    },
    {
      "id": "original-71",
      "species": "orlaya",
      "x": -4.208320023901141,
      "y": -2.044994294364512,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-71.png",
        "rect": [
          195,
          445,
          66,
          60
        ]
      }
    },
    {
      "id": "original-72",
      "species": "foxglove",
      "x": -4.317583067901973,
      "y": -1.346800710180616,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-72.png",
        "rect": [
          223,
          407,
          47,
          73
        ]
      }
    },
    {
      "id": "original-73",
      "species": "delphinium",
      "x": -4.35108646690334,
      "y": -0.8684222583024033,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-73.png",
        "rect": [
          239,
          364,
          57,
          97
        ]
      }
    },
    {
      "id": "original-74",
      "species": "delphinium",
      "x": -4.239147898379632,
      "y": -0.16840842210104995,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-74.png",
        "rect": [
          271,
          355,
          45,
          84
        ]
      }
    },
    {
      "id": "original-75",
      "species": "orlaya",
      "x": -4.228277663855178,
      "y": 0.38428291625400074,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-75.png",
        "rect": [
          289,
          354,
          60,
          66
        ]
      }
    },
    {
      "id": "original-76",
      "species": "foxglove",
      "x": -4.233066023856987,
      "y": 1.1533361997992966,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-76.png",
        "rect": [
          322,
          318,
          51,
          75
        ]
      }
    },
    {
      "id": "original-77",
      "species": "delphinium",
      "x": -4.247018773791228,
      "y": 1.6785624546774116,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-77.png",
        "rect": [
          335,
          284,
          52,
          90
        ]
      }
    },
    {
      "id": "original-78",
      "species": "delphinium",
      "x": -4.200531918211968,
      "y": 2.3059667085525826,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-78.png",
        "rect": [
          364,
          268,
          48,
          85
        ]
      }
    },
    {
      "id": "original-79",
      "species": "orlaya",
      "x": -4.330144071770812,
      "y": 2.9249265407216223,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-79.png",
        "rect": [
          383,
          267,
          53,
          61
        ]
      }
    },
    {
      "id": "original-80",
      "species": "nepeta",
      "x": -1.45,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-80.png",
        "rect": [
          234,
          610,
          77,
          59
        ]
      }
    },
    {
      "id": "original-81",
      "species": "geranium",
      "x": -1.45,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-81.png",
        "rect": [
          252,
          601,
          72,
          50
        ]
      }
    },
    {
      "id": "original-82",
      "species": "geranium",
      "x": -1.98,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-82.png",
        "rect": [
          214,
          590,
          63,
          60
        ]
      }
    },
    {
      "id": "original-83",
      "species": "alchemilla",
      "x": -1.98,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-83.png",
        "rect": [
          238,
          586,
          54,
          50
        ]
      }
    },
    {
      "id": "original-84",
      "species": "alchemilla",
      "x": -2.51,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-84.png",
        "rect": [
          194,
          585,
          57,
          54
        ]
      }
    },
    {
      "id": "original-85",
      "species": "nepeta",
      "x": -2.51,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-85.png",
        "rect": [
          205,
          561,
          68,
          56
        ]
      }
    },
    {
      "id": "original-86",
      "species": "nepeta",
      "x": -3.04,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-86.png",
        "rect": [
          164,
          560,
          74,
          62
        ]
      }
    },
    {
      "id": "original-87",
      "species": "geranium",
      "x": -3.04,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-87.png",
        "rect": [
          177,
          550,
          67,
          60
        ]
      }
    },
    {
      "id": "original-88",
      "species": "geranium",
      "x": -3.5700000000000003,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-88.png",
        "rect": [
          141,
          552,
          57,
          60
        ]
      }
    },
    {
      "id": "original-89",
      "species": "alchemilla",
      "x": -3.5700000000000003,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-89.png",
        "rect": [
          159,
          548,
          54,
          46
        ]
      }
    },
    {
      "id": "original-90",
      "species": "alchemilla",
      "x": -4.1000000000000005,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-90.png",
        "rect": [
          115,
          549,
          55,
          48
        ]
      }
    },
    {
      "id": "original-91",
      "species": "nepeta",
      "x": -4.1000000000000005,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-91.png",
        "rect": [
          131,
          525,
          61,
          52
        ]
      }
    },
    {
      "id": "original-92",
      "species": "delphinium",
      "x": -1.65,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-92.png",
        "rect": [
          544,
          282,
          50,
          90
        ]
      }
    },
    {
      "id": "original-93",
      "species": "orlaya",
      "x": -2.2199999999999998,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-93.png",
        "rect": [
          514,
          296,
          54,
          61
        ]
      }
    },
    {
      "id": "original-94",
      "species": "delphinium",
      "x": -2.79,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-94.png",
        "rect": [
          481,
          247,
          63,
          95
        ]
      }
    },
    {
      "id": "original-95",
      "species": "orlaya",
      "x": -3.36,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-95.png",
        "rect": [
          461,
          261,
          57,
          66
        ]
      }
    },
    {
      "id": "original-96",
      "species": "nepeta",
      "x": 3.233213140397615,
      "y": -3.885227521585431,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-96.png",
        "rect": [
          495,
          716,
          75,
          57
        ]
      }
    },
    {
      "id": "original-97",
      "species": "alchemilla",
      "x": 3.3551206494758072,
      "y": -3.291607079571123,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-97.png",
        "rect": [
          530,
          707,
          56,
          44
        ]
      }
    },
    {
      "id": "original-98",
      "species": "geranium",
      "x": 3.3037180524831227,
      "y": -2.6537709033740553,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-98.png",
        "rect": [
          533,
          678,
          81,
          48
        ]
      }
    },
    {
      "id": "original-99",
      "species": "nepeta",
      "x": 3.2861602597020534,
      "y": -2.001271391776588,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-99.png",
        "rect": [
          579,
          641,
          62,
          60
        ]
      }
    },
    {
      "id": "original-100",
      "species": "alchemilla",
      "x": 3.3330627947174403,
      "y": -1.4170253647899527,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-100.png",
        "rect": [
          598,
          634,
          50,
          51
        ]
      }
    },
    {
      "id": "original-101",
      "species": "geranium",
      "x": 3.3697043265122644,
      "y": -0.7001581555226843,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-101.png",
        "rect": [
          614,
          598,
          73,
          66
        ]
      }
    },
    {
      "id": "original-102",
      "species": "nepeta",
      "x": 3.2435397182417582,
      "y": -0.1622695371966965,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-102.png",
        "rect": [
          624,
          581,
          70,
          57
        ]
      }
    },
    {
      "id": "original-103",
      "species": "alchemilla",
      "x": 3.332220887227093,
      "y": 0.4285814768394344,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-103.png",
        "rect": [
          666,
          574,
          59,
          46
        ]
      }
    },
    {
      "id": "original-104",
      "species": "geranium",
      "x": 3.2752775063934427,
      "y": 1.0562425204676853,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-104.png",
        "rect": [
          685,
          536,
          72,
          60
        ]
      }
    },
    {
      "id": "original-105",
      "species": "nepeta",
      "x": 3.4026645647679676,
      "y": 1.811831667195093,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-105.png",
        "rect": [
          718,
          511,
          64,
          63
        ]
      }
    },
    {
      "id": "original-106",
      "species": "alchemilla",
      "x": 3.2954410513523604,
      "y": 2.355898019000878,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-106.png",
        "rect": [
          736,
          504,
          53,
          47
        ]
      }
    },
    {
      "id": "original-107",
      "species": "geranium",
      "x": 3.3971577249054756,
      "y": 2.935909111536793,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-107.png",
        "rect": [
          757,
          471,
          71,
          58
        ]
      }
    },
    {
      "id": "original-108",
      "species": "salvia",
      "x": 3.8125317431410783,
      "y": -3.904328956609027,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-108.png",
        "rect": [
          527,
          727,
          63,
          55
        ]
      }
    },
    {
      "id": "original-109",
      "species": "geranium",
      "x": 3.7201908951586504,
      "y": -3.2279244508772718,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-109.png",
        "rect": [
          547,
          700,
          61,
          62
        ]
      }
    },
    {
      "id": "original-110",
      "species": "salvia",
      "x": 3.720155643111111,
      "y": -2.6969205173335276,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-110.png",
        "rect": [
          566,
          679,
          59,
          55
        ]
      }
    },
    {
      "id": "original-111",
      "species": "orlaya",
      "x": 3.8067851061334603,
      "y": -2.0398059577321543,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-111.png",
        "rect": [
          600,
          656,
          51,
          61
        ]
      }
    },
    {
      "id": "original-112",
      "species": "salvia",
      "x": 3.8317837003950195,
      "y": -1.3490846955489184,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-112.png",
        "rect": [
          621,
          632,
          57,
          57
        ]
      }
    },
    {
      "id": "original-113",
      "species": "geranium",
      "x": 3.787126467702655,
      "y": -0.7880795645501045,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-113.png",
        "rect": [
          636,
          620,
          71,
          52
        ]
      }
    },
    {
      "id": "original-114",
      "species": "salvia",
      "x": 3.8628393950756967,
      "y": -0.22838468831281836,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-114.png",
        "rect": [
          670,
          599,
          52,
          56
        ]
      }
    },
    {
      "id": "original-115",
      "species": "orlaya",
      "x": 3.7695043927984972,
      "y": 0.48806056250898466,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-115.png",
        "rect": [
          689,
          566,
          52,
          60
        ]
      }
    },
    {
      "id": "original-116",
      "species": "salvia",
      "x": 3.8712593473819785,
      "y": 1.1339337147788497,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-116.png",
        "rect": [
          723,
          546,
          50,
          62
        ]
      }
    },
    {
      "id": "original-117",
      "species": "geranium",
      "x": 3.731688722690083,
      "y": 1.7049537765467329,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-117.png",
        "rect": [
          729,
          525,
          57,
          61
        ]
      }
    },
    {
      "id": "original-118",
      "species": "salvia",
      "x": 3.8017378776734074,
      "y": 2.285974258519023,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-118.png",
        "rect": [
          754,
          506,
          59,
          59
        ]
      }
    },
    {
      "id": "original-119",
      "species": "orlaya",
      "x": 3.802669741272028,
      "y": 2.9421000001249324,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-119.png",
        "rect": [
          776,
          481,
          59,
          63
        ]
      }
    },
    {
      "id": "original-120",
      "species": "foxglove",
      "x": 4.348714467282221,
      "y": -3.9593947545337063,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-120.png",
        "rect": [
          558,
          711,
          58,
          87
        ]
      }
    },
    {
      "id": "original-121",
      "species": "delphinium",
      "x": 4.193553878112415,
      "y": -3.315207345487888,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-121.png",
        "rect": [
          574,
          680,
          55,
          90
        ]
      }
    },
    {
      "id": "original-122",
      "species": "delphinium",
      "x": 4.33894918851803,
      "y": -2.7049259362433395,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-122.png",
        "rect": [
          595,
          656,
          54,
          98
        ]
      }
    },
    {
      "id": "original-123",
      "species": "orlaya",
      "x": 4.333234580544824,
      "y": -1.98591470275596,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-123.png",
        "rect": [
          626,
          667,
          50,
          58
        ]
      }
    },
    {
      "id": "original-124",
      "species": "foxglove",
      "x": 4.363684371340241,
      "y": -1.413563896156185,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-124.png",
        "rect": [
          651,
          640,
          48,
          69
        ]
      }
    },
    {
      "id": "original-125",
      "species": "delphinium",
      "x": 4.278187422203784,
      "y": -0.8124281381430587,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-125.png",
        "rect": [
          669,
          600,
          55,
          86
        ]
      }
    },
    {
      "id": "original-126",
      "species": "delphinium",
      "x": 4.254333482209001,
      "y": -0.2124991301664133,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-126.png",
        "rect": [
          684,
          570,
          54,
          94
        ]
      }
    },
    {
      "id": "original-127",
      "species": "orlaya",
      "x": 4.282179495554202,
      "y": 0.3893594306242712,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-127.png",
        "rect": [
          717,
          591,
          61,
          53
        ]
      }
    },
    {
      "id": "original-128",
      "species": "foxglove",
      "x": 4.261920792677387,
      "y": 1.0478226799856978,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-128.png",
        "rect": [
          734,
          534,
          54,
          85
        ]
      }
    },
    {
      "id": "original-129",
      "species": "delphinium",
      "x": 4.357280395905118,
      "y": 1.6798135008463122,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-129.png",
        "rect": [
          770,
          503,
          57,
          98
        ]
      }
    },
    {
      "id": "original-130",
      "species": "delphinium",
      "x": 4.35301105720973,
      "y": 2.2714117119823465,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-130.png",
        "rect": [
          781,
          498,
          56,
          82
        ]
      }
    },
    {
      "id": "original-131",
      "species": "orlaya",
      "x": 4.363713019795366,
      "y": 2.95064319817668,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-131.png",
        "rect": [
          813,
          488,
          55,
          68
        ]
      }
    },
    {
      "id": "original-132",
      "species": "nepeta",
      "x": 1.45,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-132.png",
        "rect": [
          379,
          686,
          71,
          54
        ]
      }
    },
    {
      "id": "original-133",
      "species": "geranium",
      "x": 1.45,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-133.png",
        "rect": [
          404,
          667,
          58,
          61
        ]
      }
    },
    {
      "id": "original-134",
      "species": "geranium",
      "x": 1.98,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-134.png",
        "rect": [
          411,
          704,
          71,
          50
        ]
      }
    },
    {
      "id": "original-135",
      "species": "alchemilla",
      "x": 1.98,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-135.png",
        "rect": [
          434,
          692,
          56,
          45
        ]
      }
    },
    {
      "id": "original-136",
      "species": "alchemilla",
      "x": 2.51,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-136.png",
        "rect": [
          444,
          720,
          52,
          50
        ]
      }
    },
    {
      "id": "original-137",
      "species": "nepeta",
      "x": 2.51,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-137.png",
        "rect": [
          447,
          699,
          67,
          59
        ]
      }
    },
    {
      "id": "original-138",
      "species": "nepeta",
      "x": 3.04,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-138.png",
        "rect": [
          456,
          726,
          69,
          56
        ]
      }
    },
    {
      "id": "original-139",
      "species": "geranium",
      "x": 3.04,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-139.png",
        "rect": [
          491,
          714,
          49,
          55
        ]
      }
    },
    {
      "id": "original-140",
      "species": "geranium",
      "x": 3.5700000000000003,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-140.png",
        "rect": [
          495,
          738,
          67,
          57
        ]
      }
    },
    {
      "id": "original-141",
      "species": "alchemilla",
      "x": 3.5700000000000003,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-141.png",
        "rect": [
          511,
          735,
          58,
          44
        ]
      }
    },
    {
      "id": "original-142",
      "species": "alchemilla",
      "x": 4.1000000000000005,
      "y": -4.48,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-142.png",
        "rect": [
          521,
          767,
          55,
          45
        ]
      }
    },
    {
      "id": "original-143",
      "species": "nepeta",
      "x": 4.1000000000000005,
      "y": -4.0,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-143.png",
        "rect": [
          531,
          744,
          78,
          54
        ]
      }
    },
    {
      "id": "original-144",
      "species": "delphinium",
      "x": 1.65,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-144.png",
        "rect": [
          702,
          370,
          52,
          88
        ]
      }
    },
    {
      "id": "original-145",
      "species": "orlaya",
      "x": 2.2199999999999998,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-145.png",
        "rect": [
          725,
          412,
          65,
          64
        ]
      }
    },
    {
      "id": "original-146",
      "species": "delphinium",
      "x": 2.79,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-146.png",
        "rect": [
          768,
          399,
          57,
          90
        ]
      }
    },
    {
      "id": "original-147",
      "species": "orlaya",
      "x": 3.36,
      "y": 3.69,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-147.png",
        "rect": [
          785,
          443,
          58,
          59
        ]
      }
    },
    {
      "id": "original-148",
      "species": "rose",
      "x": -3.42,
      "y": 3.14,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-148.png",
        "rect": [
          400,
          225,
          123,
          125
        ]
      }
    },
    {
      "id": "original-149",
      "species": "mock",
      "x": 3.42,
      "y": 3.14,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-149.png",
        "rect": [
          740,
          415,
          111,
          116
        ]
      }
    },
    {
      "id": "original-150",
      "species": "climber",
      "x": -1.03,
      "y": 2.96,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-150.png",
        "rect": [
          545,
          285,
          81,
          127
        ]
      }
    },
    {
      "id": "original-151",
      "species": "climber",
      "x": 1.03,
      "y": 2.96,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-151.png",
        "rect": [
          606,
          293,
          83,
          173
        ]
      }
    },
    {
      "id": "original-152",
      "species": "boxwood",
      "x": -1.04,
      "y": -4.25,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-152.png",
        "rect": [
          268,
          595,
          69,
          68
        ]
      }
    },
    {
      "id": "original-153",
      "species": "boxwood",
      "x": 1.04,
      "y": -4.25,
      "z": 0.17,
      "scale": 1,
      "matureSprite": {
        "file": "original-153.png",
        "rect": [
          371,
          649,
          69,
          69
        ]
      }
    },
    {
      "id": "original-154",
      "species": "potted",
      "x": 1.65,
      "y": 4.03,
      "z": 0.74,
      "scale": 1,
      "matureSprite": {
        "file": "original-154.png",
        "rect": [
          727,
          378,
          41,
          47
        ]
      }
    },
    {
      "id": "original-155",
      "species": "potted",
      "x": -1.62,
      "y": 4.05,
      "z": 0.62,
      "scale": 1,
      "matureSprite": {
        "file": "original-155.png",
        "rect": [
          567,
          295,
          35,
          47
        ]
      }
    }
  ],
  "labels": {
    "gussuri": "ぐっすり",
    "suyasuya": "すやすや",
    "missing": "未記録（すやすやとして育つ）"
  }
};
