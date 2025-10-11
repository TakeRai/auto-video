# Python Gemini TTS サンプル

Zenn記事を参考にしたPython実装によるGemini TTSサンプルです。

## セットアップ

```bash
# 仮想環境作成（推奨）
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 依存関係インストール
pip install -r requirements.txt
```

## 実行方法

```bash
# シングルスピーカーテスト
python single_speaker.py

# マルチスピーカー美容対談テスト  
python multi_speaker.py
```

## 環境設定

プロジェクトルートの`.env`ファイルにGemini APIキーを設定：

```bash
GEMINI_API_KEY=your_gemini_api_key_here
```

## 出力

音声ファイルは`output/`ディレクトリに保存されます：
- `single_speaker.wav` - シングルスピーカー音声
- `beauty_conversation.wav` - 美容対談音声