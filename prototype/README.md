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
