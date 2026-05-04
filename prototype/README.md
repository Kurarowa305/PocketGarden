# Prototype APK Build

`prototype` の APK をローカルでビルドする手順です。

## 前提条件

- Node.js 20 系
- npm
- JDK 17
- Android SDK
  - Android SDK Platform 36
  - Android SDK Build-Tools 36.0.0

## 1. Android SDK のパスを設定する

`prototype/android/local.properties` に Android SDK のパスを書きます。

```properties
sdk.dir=/path/to/Android/Sdk
```

例:

```properties
sdk.dir=/home/yourname/android-sdk
```

## 2. 依存関係をインストールする

```bash
cd prototype
npm ci
```

## 3. JDK 17 を使う

`java -version` で JDK 17 になっていることを確認します。

```bash
java -version
export JAVA_HOME=/path/to/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
```

Gradle は Java 17 必須です。Java 11 のままだと `Android Gradle plugin requires Java 17 to run.` で失敗します。

## 4. APK をビルドする

```bash
cd prototype/android
./gradlew assembleRelease
```

WSL / 低メモリ環境では、通常の `assembleRelease` はかなり重くなります。`newArchEnabled=true` と 4 ABI (`armeabi-v7a, arm64-v8a, x86, x86_64`) の組み合わせで React Native の C++ ビルドが並列に走るためです。

その場合は、プロトタイプ確認用として arm64 向けの軽量ビルドを優先してください。

```bash
cd prototype
npm run build:android:local:lowmem
```

このコマンドは次を行います。

- `--no-daemon`: Gradle daemon の常駐を避ける
- `-Dorg.gradle.workers.max=2`: 並列ワーカー数を抑える
- `-PreactNativeArchitectures=arm64-v8a`: 物理端末向けの 1 ABI のみに絞る
- `-PnewArchEnabled=false`: New Architecture の C++ codegen / native build を避ける

補足:

- この low-memory ビルドは arm64 Android 実機向けです。x86 / x86_64 エミュレータ用 APK にはなりません。
- WSL 上で Ubuntu ごと落ちる場合は、まずこの low-memory ビルドを使ってください。
- さらに安定性を優先するなら、ローカル release ビルドではなく `npm run build:android:preview` で EAS のリモートビルドを使うのが安全です。

## 5. 出力された APK を確認する

生成先:

```text
prototype/android/app/build/outputs/apk/release/app-release.apk
```

必要なら `dist` にコピーします。

```bash
cd prototype
mkdir -p dist
cp android/app/build/outputs/apk/release/app-release.apk dist/SlumberGarden-release.apk
```

## 注意

- `release` ビルドは現在 `prototype/android/app/build.gradle` で debug keystore 署名です。
- 本番配布用ではなく、プロトタイプ確認用の APK として扱ってください。
- `./gradlew clean assembleRelease` は New Architecture の codegen 参照で失敗することがあります。必要以上に `clean` を挟まず、ローカル確認では上記の low-memory ビルドを優先してください。
