# Google Gemini TTS サンプル

Google Gemini APIを使用したText-to-Speech機能のサンプルコードです。

## 機能

- シングルスピーカー音声生成
- マルチスピーカー音声生成（最大2名）
- 感情・スタイル制御
- 美容対談サンプル

## 実行方法

```bash
# シングルスピーカーサンプル
npm run sample:tts-single

# マルチスピーカーサンプル  
npm run sample:tts-multi

# 美容対談サンプル
npm run sample:beauty-dialog
```

## 設定

`.env`ファイルにGemini APIキーを設定：

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```