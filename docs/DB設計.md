# Slumber Garden DynamoDB設計資料

`GenerationJob.baseImageId` を使う生成ジョブは従来の画像編集方式を前提とした設計。3Dシーン方式のPoCでは、シーン状態と成長履歴の保存を検証し、本番のシーン参照やスキーマは検証後に検討する。詳細は[画像生成設計](画像生成設計.md)を参照。

## 1. 設計方針

| 項目       | 方針                        |
| -------- | ------------------------- |
| テーブル構成   | 単一テーブル                    |
| テーブル名例   | `SlumberGarden`           |
| 主キー      | `PK`, `SK`                |
| ユーザー管理   | 初回起動時に内部ユーザーを自動作成         |
| 睡眠記録     | DBに保存する。修正なし、`PutItem` のみ |
| 箱庭サイクル   | 7日で1サイクル                  |
| 平均睡眠時間   | `CycleSleepSummary` に分離   |
| Snapshot | サイクル終了時に作成し、保存時点のデータをコピー  |
| 画像生成     | `GenerationJob` による非同期処理  |
| 画像実体     | S3に保存                     |
| 画像参照情報   | `ImageMetadata` に保存       |
| 課金・解放状態  | `Unlock` で管理              |

---

## 2. エンティティ一覧

| エンティティ                | 役割                       |
| --------------------- | ------------------------ |
| `User`                | 内部ユーザー、設定情報              |
| `CurrentCyclePointer` | 現在の庭を高速取得するための参照情報       |
| `GardenCycle`         | 7日単位の庭サイクル本体             |
| `SleepRecord`         | 日ごとの睡眠記録                 |
| `CycleSleepSummary`   | サイクルごとの睡眠集計              |
| `Snapshot`            | サイクル終了時点の庭の保存記録          |
| `GenerationJob`       | 非同期画像生成ジョブ               |
| `TransferCode`        | 端末引き継ぎコード                |
| `ImageMetadata`       | 画像IDとS3保存先の対応            |
| `Unlock`              | テーマ、ライティング、高解像度出力などの解放状態 |

---

# 3. アイテム設計

## 3.1 User

| 項目         | 内容                                                                                    |
| ---------- | ------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                                       |
| SK         | `PROFILE`                                                                             |
| entityType | `User`                                                                                |
| 用途         | 内部ユーザー管理、設定管理、現在サイクル参照                                                                |
| 主な属性       | `userId`, `sleepDataSourceType`, `currentCycleId`, `status`, `createdAt`, `updatedAt` |
| 備考         | ログイン不要でも、サーバー側ではユーザー単位でデータを管理する                                                       |

```json
{
  "PK": "USER#u_001",
  "SK": "PROFILE",
  "entityType": "User",
  "userId": "u_001",
  "sleepDataSourceType": "manual",
  "currentCycleId": "cycle_2026-04-26",
  "status": "active",
  "createdAt": "2026-04-26T00:00:00Z",
  "updatedAt": "2026-04-26T00:00:00Z"
}
```

---

## 3.2 CurrentCyclePointer

| 項目         | 内容                                                                                          |
| ---------- | ------------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                                             |
| SK         | `CURRENT_CYCLE`                                                                             |
| entityType | `CurrentCyclePointer`                                                                       |
| 用途         | ホーム画面、ウィジェット表示用の現在状態取得                                                                      |
| 主な属性       | `userId`, `cycleId`, `cycleStartedAt`, `dayNumber`, `themeId`, `latestImageId`, `updatedAt` |
| 備考         | `GardenCycle` を正としつつ、現在表示用の軽量参照として持つ                                                        |

```json
{
  "PK": "USER#u_001",
  "SK": "CURRENT_CYCLE",
  "entityType": "CurrentCyclePointer",
  "userId": "u_001",
  "cycleId": "cycle_2026-04-26",
  "cycleStartedAt": "2026-04-26",
  "dayNumber": 3,
  "themeId": "theme_japanese_garden",
  "latestImageId": "img_003",
  "updatedAt": "2026-04-28T07:30:00Z"
}
```

---

## 3.3 GardenCycle

| 項目         | 内容                                                                                                                                                                                             |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                                                                                                                                                |
| SK         | `CYCLE#<cycleStartedAt>`                                                                                                                                                                       |
| entityType | `GardenCycle`                                                                                                                                                                                  |
| 用途         | 7日単位の庭サイクル本体、評価履歴、画像履歴                                                                                                                                                                         |
| 主な属性       | `userId`, `cycleId`, `cycleStartedAt`, `cycleEndedAt`, `themeId`, `dayNumber`, `latestImageId`, `imageIds`, `evaluations`, `effectiveEvaluations`, `sUsed`, `status`, `createdAt`, `updatedAt` |
| 備考         | 平均睡眠時間は持たず、`CycleSleepSummary` に分離する                                                                                                                                                           |

```json
{
  "PK": "USER#u_001",
  "SK": "CYCLE#2026-04-26",
  "entityType": "GardenCycle",
  "userId": "u_001",
  "cycleId": "cycle_2026-04-26",
  "cycleStartedAt": "2026-04-26",
  "cycleEndedAt": "2026-05-02",
  "themeId": "theme_japanese_garden",
  "dayNumber": 3,
  "latestImageId": "img_003",
  "imageIds": ["img_001", "img_002", "img_003"],
  "evaluations": {
    "1": "A",
    "2": "S",
    "3": "S"
  },
  "effectiveEvaluations": {
    "1": "A",
    "2": "S",
    "3": "AA"
  },
  "sUsed": true,
  "status": "active",
  "createdAt": "2026-04-26T00:00:00Z",
  "updatedAt": "2026-04-28T07:30:00Z"
}
```

### evaluationRank と effectiveEvaluationRank

| 項目                        | 意味                |
| ------------------------- | ----------------- |
| `evaluationRank`          | 睡眠データから算出された本来の評価 |
| `effectiveEvaluationRank` | 庭の成長・画像生成に実際に使う評価 |

従来のDB設計では、2回目以降の S を内部的に AA として扱う。3DのローカルPoCでは、元の睡眠評価と配置に使う区分を別に扱い、ランドマークの実配置を基準に次回の候補を決める。条件は[画像生成設計](画像生成設計.md)を参照。

---

## 3.4 SleepRecord

| 項目         | 内容                                                                                                                                                       |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>#SLEEP`                                                                                                                                    |
| SK         | `DATE#<sleepDate>`                                                                                                                                       |
| entityType | `SleepRecord`                                                                                                                                            |
| 用途         | 日ごとの睡眠データ保存、睡眠詳細表示                                                                                                                                       |
| 操作         | `PutItem` のみ                                                                                                                                             |
| 主な属性       | `userId`, `cycleId`, `sleepDate`, `dayNumber`, `bedtimeAt`, `wakeupAt`, `sleepDurationMinutes`, `evaluationRank`, `effectiveEvaluationRank`, `createdAt` |
| GSI        | `GSI_SLEEP_BY_CYCLE`                                                                                                                                     |
| GSI PK     | `GSI2PK = CYCLE#<cycleId>#SLEEP`                                                                                                                         |
| GSI SK     | `GSI2SK = DAY#<dayNumber>`                                                                                                                               |
| GSI用途      | サイクル内の睡眠記録一覧取得                                                                                                                                           |
| 備考         | 睡眠記録の修正は行わない。重複防止には条件付きPutを使う                                                                                                                            |

```json
{
  "PK": "USER#u_001#SLEEP",
  "SK": "DATE#2026-04-28",
  "entityType": "SleepRecord",
  "userId": "u_001",
  "cycleId": "cycle_2026-04-26",
  "sleepDate": "2026-04-28",
  "dayNumber": 3,
  "bedtimeAt": "2026-04-27T23:40:00+09:00",
  "wakeupAt": "2026-04-28T07:10:00+09:00",
  "sleepDurationMinutes": 450,
  "evaluationRank": "S",
  "effectiveEvaluationRank": "A",
  "GSI2PK": "CYCLE#cycle_2026-04-26#SLEEP",
  "GSI2SK": "DAY#3",
  "createdAt": "2026-04-28T07:15:00Z"
}
```

---

## 3.5 CycleSleepSummary

| 項目         | 内容                                                                                                                                                          |
| ---------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                                                                                                             |
| SK         | `SLEEP_SUMMARY#<cycleStartedAt>`                                                                                                                            |
| entityType | `CycleSleepSummary`                                                                                                                                         |
| 用途         | サイクルごとの睡眠集計、過去サイクルの平均睡眠時間一覧                                                                                                                                 |
| 主な属性       | `userId`, `cycleId`, `cycleStartedAt`, `cycleEndedAt`, `recordedDays`, `totalSleepDurationMinutes`, `averageSleepDurationMinutes`, `createdAt`, `updatedAt` |
| GSI        | `GSI_CYCLE_SLEEP_SUMMARY`                                                                                                                                   |
| GSI PK     | `GSI3PK = USER#<userId>#CYCLE_SLEEP_SUMMARY`                                                                                                                |
| GSI SK     | `GSI3SK = <cycleStartedAt>`                                                                                                                                 |
| GSI用途      | 過去サイクルの平均睡眠時間一覧取得                                                                                                                                           |
| 備考         | `GardenCycle` から睡眠集計を分離し、睡眠データのみを引きやすくする                                                                                                                    |

```json
{
  "PK": "USER#u_001",
  "SK": "SLEEP_SUMMARY#2026-04-26",
  "entityType": "CycleSleepSummary",
  "userId": "u_001",
  "cycleId": "cycle_2026-04-26",
  "cycleStartedAt": "2026-04-26",
  "cycleEndedAt": "2026-05-02",
  "recordedDays": 7,
  "totalSleepDurationMinutes": 3010,
  "averageSleepDurationMinutes": 430,
  "GSI3PK": "USER#u_001#CYCLE_SLEEP_SUMMARY",
  "GSI3SK": "2026-04-26",
  "createdAt": "2026-05-02T23:59:59Z",
  "updatedAt": "2026-05-02T23:59:59Z"
}
```

---

## 3.6 Snapshot

| 項目         | 内容                                                                                                                                                                                                                               |
| ---------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                                                                                                                                                                                  |
| SK         | `SNAPSHOT#<cycleEndedAt>#<snapshotId>`                                                                                                                                                                                           |
| entityType | `Snapshot`                                                                                                                                                                                                                       |
| 用途         | サイクル終了時点の庭をライブラリに保存                                                                                                                                                                                                              |
| 主な属性       | `userId`, `snapshotId`, `cycleId`, `cycleStartedAt`, `cycleEndedAt`, `themeId`, `finalDayNumber`, `latestImageId`, `imageIds`, `evaluations`, `effectiveEvaluations`, `recordedDays`, `averageSleepDurationMinutes`, `createdAt` |
| 備考         | 保存時点の表示に必要なデータをコピーする。Snapshot単体でライブラリ表示しやすくする                                                                                                                                                                                    |

```json
{
  "PK": "USER#u_001",
  "SK": "SNAPSHOT#2026-05-02#snap_001",
  "entityType": "Snapshot",
  "userId": "u_001",
  "snapshotId": "snap_001",
  "cycleId": "cycle_2026-04-26",
  "cycleStartedAt": "2026-04-26",
  "cycleEndedAt": "2026-05-02",
  "themeId": "theme_japanese_garden",
  "finalDayNumber": 7,
  "latestImageId": "img_007",
  "imageIds": [
    "img_001",
    "img_002",
    "img_003",
    "img_004",
    "img_005",
    "img_006",
    "img_007"
  ],
  "evaluations": {
    "1": "A",
    "2": "S",
    "3": "S",
    "4": "B",
    "5": "A",
    "6": "C",
    "7": "A"
  },
  "effectiveEvaluations": {
    "1": "A",
    "2": "S",
    "3": "A",
    "4": "B",
    "5": "A",
    "6": "C",
    "7": "A"
  },
  "recordedDays": 7,
  "averageSleepDurationMinutes": 430,
  "createdAt": "2026-05-02T23:59:59Z"
}
```

---

## 3.7 GenerationJob

| 項目         | 内容                                                                                                                                                                                                   |
| ---------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                                                                                                                                                      |
| SK         | `JOB#<requestedAt>#<jobId>`                                                                                                                                                                          |
| entityType | `GenerationJob`                                                                                                                                                                                      |
| 用途         | 非同期画像生成ジョブの管理                                                                                                                                                                                        |
| 主な属性       | `userId`, `jobId`, `cycleId`, `dayNumber`, `baseImageId`, `evaluationRank`, `effectiveEvaluationRank`, `themeId`, `status`, `requestedAt`, `startedAt`, `completedAt`, `resultImageId`, `retryCount` |
| GSI        | `GSI_JOB_STATUS`                                                                                                                                                                                     |
| GSI PK     | `GSI1PK = JOB_STATUS#<status>`                                                                                                                                                                       |
| GSI SK     | `GSI1SK = <requestedAt>`                                                                                                                                                                             |
| GSI用途      | 未処理ジョブ取得                                                                                                                                                                                             |
| 備考         | GSIで `queued` ジョブを取得し、ワーカーが処理する                                                                                                                                                                      |

```json
{
  "PK": "USER#u_001",
  "SK": "JOB#2026-04-28T07:15:00Z#job_001",
  "entityType": "GenerationJob",
  "userId": "u_001",
  "jobId": "job_001",
  "cycleId": "cycle_2026-04-26",
  "dayNumber": 3,
  "baseImageId": "img_002",
  "evaluationRank": "S",
  "effectiveEvaluationRank": "A",
  "themeId": "theme_japanese_garden",
  "status": "queued",
  "requestedAt": "2026-04-28T07:15:00Z",
  "startedAt": null,
  "completedAt": null,
  "resultImageId": null,
  "retryCount": 0,
  "GSI1PK": "JOB_STATUS#queued",
  "GSI1SK": "2026-04-28T07:15:00Z"
}
```

---

## 3.8 TransferCode

| 項目         | 内容                                                                      |
| ---------- | ----------------------------------------------------------------------- |
| PK         | `TRANSFER#<transferCode>`                                               |
| SK         | `META`                                                                  |
| entityType | `TransferCode`                                                          |
| 用途         | 引き継ぎコードから `userId` を取得                                                  |
| 主な属性       | `transferCode`, `userId`, `issuedAt`, `expiresAt`, `ttlEpoch`, `status` |
| 備考         | `transferCode` をキーにして直接 `GetItem` できるようにする                              |

```json
{
  "PK": "TRANSFER#ABCD-1234",
  "SK": "META",
  "entityType": "TransferCode",
  "transferCode": "ABCD-1234",
  "userId": "u_001",
  "issuedAt": "2026-04-26T10:00:00Z",
  "expiresAt": "2026-05-26T10:00:00Z",
  "ttlEpoch": 1779789600,
  "status": "active"
}
```

---

## 3.9 ImageMetadata

| 項目         | 内容                                                                                                    |
| ---------- | ----------------------------------------------------------------------------------------------------- |
| PK         | `IMAGE#<imageId>`                                                                                     |
| SK         | `META`                                                                                                |
| entityType | `ImageMetadata`                                                                                       |
| 用途         | 画像IDからS3保存先を取得                                                                                        |
| 主な属性       | `imageId`, `userId`, `cycleId`, `jobId`, `storageKey`, `resolutionType`, `renderVariant`, `createdAt` |
| 備考         | 画像実体はDynamoDBに保存せず、S3に保存する                                                                            |

```json
{
  "PK": "IMAGE#img_003",
  "SK": "META",
  "entityType": "ImageMetadata",
  "imageId": "img_003",
  "userId": "u_001",
  "cycleId": "cycle_2026-04-26",
  "jobId": "job_001",
  "storageKey": "gardens/u_001/cycle_2026-04-26/day3.png",
  "resolutionType": "standard",
  "renderVariant": "normal",
  "createdAt": "2026-04-28T07:30:00Z"
}
```

---

## 3.10 Unlock

| 項目         | 内容                                                                   |
| ---------- | -------------------------------------------------------------------- |
| PK         | `USER#<userId>`                                                      |
| SK         | `UNLOCK#<unlockType>#<targetId>`                                     |
| entityType | `Unlock`                                                             |
| 用途         | テーマ、ライティング、高解像度出力などの解放状態                                             |
| 主な属性       | `userId`, `unlockType`, `targetId`, `source`, `status`, `unlockedAt` |
| 備考         | Userの配列ではなく個別アイテムとして持ち、一覧取得・個別判定を可能にする                               |

```json
{
  "PK": "USER#u_001",
  "SK": "UNLOCK#THEME#theme_japanese_garden",
  "entityType": "Unlock",
  "userId": "u_001",
  "unlockType": "THEME",
  "targetId": "theme_japanese_garden",
  "source": "purchase",
  "status": "active",
  "unlockedAt": "2026-04-26T10:00:00Z"
}
```

---

# 4. アクセスパターン

|    AP | 用途                               | 操作        | 対象エンティティ            | キー / 条件                                                     |
| ----: | -------------------------------- | --------- | ------------------- | ----------------------------------------------------------- |
| AP-01 | ユーザー作成                           | Put       | User                | `USER#<userId> / PROFILE`                                   |
| AP-02 | ユーザー設定取得                         | Get       | User                | `USER#<userId> / PROFILE`                                   |
| AP-03 | ユーザー設定更新                         | Update    | User                | `USER#<userId> / PROFILE`                                   |
| AP-04 | 現在の庭取得                           | Get       | CurrentCyclePointer | `USER#<userId> / CURRENT_CYCLE`                             |
| AP-05 | 現在の庭サイクル詳細取得                     | Get       | GardenCycle         | `USER#<userId> / CYCLE#<cycleStartedAt>`                    |
| AP-06 | 新規サイクル作成                         | Put       | GardenCycle         | `USER#<userId> / CYCLE#<cycleStartedAt>`                    |
| AP-07 | 新サイクル開始時のCurrentCyclePointer差し替え | Update    | CurrentCyclePointer | `USER#<userId> / CURRENT_CYCLE`                             |
| AP-08 | 睡眠データ保存                          | Put       | SleepRecord         | `USER#<userId>#SLEEP / DATE#<sleepDate>`                    |
| AP-09 | その日の睡眠詳細取得                       | Get       | SleepRecord         | `USER#<userId>#SLEEP / DATE#<sleepDate>`                    |
| AP-10 | 現在サイクルの睡眠時間・評価一覧取得               | Query GSI | SleepRecord         | `GSI2PK = CYCLE#<cycleId>#SLEEP`                            |
| AP-11 | 睡眠評価を庭へ反映                        | Update    | GardenCycle         | `evaluations`, `effectiveEvaluations`, `sUsed`, `dayNumber` |
| AP-12 | CycleSleepSummary作成              | Put       | CycleSleepSummary   | `USER#<userId> / SLEEP_SUMMARY#<cycleStartedAt>`            |
| AP-13 | 過去サイクルの平均睡眠時間一覧取得                | Query GSI | CycleSleepSummary   | `GSI3PK = USER#<userId>#CYCLE_SLEEP_SUMMARY`                |
| AP-14 | 画像生成ジョブ作成                        | Put       | GenerationJob       | `USER#<userId> / JOB#<requestedAt>#<jobId>`                 |
| AP-15 | 未処理ジョブ取得                         | Query GSI | GenerationJob       | `GSI1PK = JOB_STATUS#queued`                                |
| AP-16 | ジョブを処理中に更新                       | Update    | GenerationJob       | `queued → processing`                                       |
| AP-17 | ジョブ完了更新                          | Update    | GenerationJob       | `processing → completed`                                    |
| AP-18 | ジョブ失敗更新                          | Update    | GenerationJob       | `processing → failed`                                       |
| AP-19 | 生成完了後にGardenCycleの画像情報更新         | Update    | GardenCycle         | `latestImageId`, `imageIds`                                 |
| AP-20 | 生成完了後にCurrentCyclePointerの表示情報更新 | Update    | CurrentCyclePointer | `latestImageId`, `dayNumber`                                |
| AP-21 | サイクル終了時Snapshot作成                | Put       | Snapshot            | `USER#<userId> / SNAPSHOT#<cycleEndedAt>#<snapshotId>`      |
| AP-22 | Snapshot一覧取得                     | Query     | Snapshot            | `PK = USER#<userId>` + `begins_with(SK, SNAPSHOT#)`         |
| AP-23 | Snapshot詳細取得                     | Get       | Snapshot            | `USER#<userId> / SNAPSHOT#<cycleEndedAt>#<snapshotId>`      |
| AP-24 | 引き継ぎコード発行                        | Put       | TransferCode        | `TRANSFER#<transferCode> / META`                            |
| AP-25 | 引き継ぎコードからユーザー取得                  | Get       | TransferCode        | `TRANSFER#<transferCode> / META`                            |
| AP-26 | 画像メタデータ保存                        | Put       | ImageMetadata       | `IMAGE#<imageId> / META`                                    |
| AP-27 | 画像メタデータ取得                        | Get       | ImageMetadata       | `IMAGE#<imageId> / META`                                    |
| AP-28 | Unlock一覧取得                       | Query     | Unlock              | `PK = USER#<userId>` + `begins_with(SK, UNLOCK#)`           |
| AP-29 | 特定Unlock確認                       | Get       | Unlock              | `USER#<userId> / UNLOCK#<unlockType>#<targetId>`            |
| AP-30 | Unlock保存                         | Put       | Unlock              | `USER#<userId> / UNLOCK#<unlockType>#<targetId>`            |

---

# 5. 睡眠記録フロー

```plantuml
@startuml
title Slumber Garden 睡眠記録フロー

actor User as user
participant "App" as app
participant "Sleep Record API" as api
database "DynamoDB\nSlumberGarden" as db
queue "GSI_JOB_STATUS\nqueued jobs" as gsi
participant "Image Generation Worker" as worker
participant "S3\nGarden Images" as s3

== 睡眠記録 ==

user -> app : 睡眠記録
app -> api : 就寝時刻・起床時刻・睡眠時間を送信

api -> db : AP-04 現在の庭取得\nGet CurrentCyclePointer
api -> db : AP-05 現在サイクル詳細取得\nGet GardenCycle

api -> api : evaluationRank算出
api -> api : Sランク制御\neffectiveEvaluationRank算出

api -> db : AP-08 SleepRecord保存\nPutItem
api -> db : AP-11 GardenCycleへ評価反映
api -> db : AP-14 GenerationJob作成\nstatus=queued

api --> app : 記録完了\n画像生成は非同期

== 非同期画像生成 ==

worker -> gsi : AP-15 未処理ジョブ取得
gsi --> worker : queued jobs

worker -> db : AP-16 ジョブ処理中更新\nqueued -> processing
worker -> s3 : baseImageIdの画像取得
worker -> worker : 画像生成
worker -> s3 : 新画像保存

worker -> db : AP-26 ImageMetadata保存
worker -> db : AP-17 GenerationJob完了更新
worker -> db : AP-19 GardenCycle画像情報更新
worker -> db : AP-20 CurrentCyclePointer表示情報更新

@enduml
```

---

# 6. エンティティ関係図

```plantuml
@startuml
title Slumber Garden エンティティ関係図

rectangle "User" as User
rectangle "CurrentCyclePointer" as Pointer
rectangle "GardenCycle" as Cycle
rectangle "SleepRecord" as Sleep
rectangle "CycleSleepSummary" as Summary
rectangle "Snapshot" as Snapshot
rectangle "GenerationJob" as Job
rectangle "ImageMetadata" as Image
rectangle "TransferCode" as Transfer
rectangle "Unlock" as Unlock

User --> Pointer : currentCycleId
Pointer --> Cycle : cycleId

Cycle --> Sleep : cycleId
Summary --> Sleep : cycleId単位で集計

Snapshot --> Cycle : cycleId
Snapshot --> Summary : 平均睡眠時間をコピー
Snapshot --> Image : latestImageId / imageIds

Job --> Cycle : cycleId
Job --> Image : resultImageId

Cycle --> Image : latestImageId / imageIds
Transfer --> User : userId
Unlock --> User : userId

@enduml
```
