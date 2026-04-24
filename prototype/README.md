# Slumber Garden Prototype

`docs/service-overview.md` を元に作成したモバイル向けフロントエンドプロトタイプです。

## 実装範囲
- フロントエンドのみ
- バックエンド処理（睡眠評価・画像生成・保存）はすべてダミーデータ/擬似非同期
- 3タブ構成
  - `Home`: 箱庭表示、手動記録（おやすみ/おはよう）、スナップショット保存、ウィジェット反映表示
  - `Log`: 週次/月次トレンド、データ取得方式切替、睡眠記録一覧
  - `Library`: スナップショット一覧と詳細モーダル

## 主要仕様との対応
- 7日1サイクルの庭成長
- Sランク週1回制御（2回目以降はA扱い）
- スナップショット保存（画像ID/テーマ/経過日数/評価履歴）
- OS連携想定（HealthKit / Health Connect）切替UI
- ウィジェット更新状態の表示

## セットアップ
```bash
cd prototype
npm install
```

## 実機での起動（開発）
```bash
npm run start
```
- Android: `a` キー
- iOS: `i` キー（macOS + Xcode）
- Expo Go でQR読み取りでも可

## 型チェック
```bash
npm run typecheck
```

## スマホ向けバイナリ生成
`eas.json` を同梱済みです。

### Android APK（配布テスト用）
```bash
npm run build:android:preview
```

### iOS内部配布ビルド
```bash
npm run build:ios:preview
```

## ダミーデータ配置
- `src/data/mockData.ts`
  - 睡眠記録
  - 箱庭状態
  - スナップショット
  - 擬似評価/擬似生成ロジック
