# API Samples

このディレクトリには、各種APIの動作確認用サンプルコードが含まれています。

## ディレクトリ構成

```
samples/
├── gemini-tts/          # Google Gemini TTS API サンプル
├── sheets-api/          # Google Sheets API サンプル  
├── audio-processing/    # 音声処理関連サンプル
└── README.md           # このファイル
```

## 使用方法

各ディレクトリ内のREADMEを参照してください。

## 環境設定

プロジェクトルートの`.env`ファイルにAPIキーを設定してください：

```bash
# Google Gemini API
GEMINI_API_KEY=your_gemini_api_key_here

# Google Sheets API  
GOOGLE_SHEETS_API_KEY=your_sheets_api_key_here
SPREADSHEET_ID=your_spreadsheet_id_here
```