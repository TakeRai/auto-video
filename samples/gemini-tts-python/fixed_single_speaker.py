import os
import google.generativeai as genai
from dotenv import load_dotenv
import wave
import struct

# 環境変数読み込み
load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')

def create_wav_file(pcm_data, output_path, sample_rate=24000, channels=1, sample_width=2):
    """PCMデータをWAVファイルとして保存"""
    with wave.open(output_path, 'wb') as wav_file:
        wav_file.setnchannels(channels)        # モノラル
        wav_file.setsampwidth(sample_width)    # 16-bit
        wav_file.setframerate(sample_rate)     # 24kHz
        wav_file.writeframes(pcm_data)

def fixed_single_speaker_tts():
    """修正版シングルスピーカーTTS"""
    
    # APIキー設定
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise ValueError('GEMINI_API_KEY not found in environment variables')
    
    genai.configure(api_key=api_key)
    
    # 美容スクリプト
    text = """
    こんにちは！今日は最新のスキンケアトレンドについてお話しします。
    特に注目したいのは、ビタミンC誘導体を使った美容液です。
    この成分は肌の透明感を高め、シミやくすみの改善に効果があります。
    毎日のお手入れに取り入れて、美しい肌を目指しましょう。
    """
    
    print('🎵 修正版シングルスピーカー音声生成開始...')
    print(f'テキスト: {text.strip()}')
    
    try:
        # Gemini クライアント作成
        client = genai.GenerativeModel('gemini-2.5-flash-preview-tts')
        
        # TTS生成
        response = client.generate_content(
            text,
            generation_config={
                "response_modalities": ["AUDIO"]
            }
        )
        
        # 音声データを保存
        if response.candidates and len(response.candidates) > 0:
            candidate = response.candidates[0]
            if candidate.content and candidate.content.parts:
                for part in candidate.content.parts:
                    if hasattr(part, 'inline_data') and part.inline_data:
                        # レスポンス詳細確認
                        mime_type = part.inline_data.mime_type
                        pcm_data = part.inline_data.data
                        
                        print(f'📋 音声データ情報:')
                        print(f'  MIME Type: {mime_type}')
                        print(f'  PCMデータサイズ: {len(pcm_data)} bytes')
                        
                        # outputディレクトリ作成
                        output_dir = '/Users/takeuchiraiaoi/work/beauty/auto-video/samples/gemini-tts-python/output'
                        os.makedirs(output_dir, exist_ok=True)
                        
                        # 正しいWAVファイルとして保存
                        output_path = f'{output_dir}/fixed_single_speaker.wav'
                        create_wav_file(pcm_data, output_path)
                        
                        # ファイル情報
                        file_size = os.path.getsize(output_path)
                        duration = len(pcm_data) / (24000 * 2)  # 24kHz, 16-bit
                        
                        print(f'✅ 正しいWAVファイルを保存しました: {output_path}')
                        print(f'📊 ファイルサイズ: {file_size / 1024:.2f} KB')
                        print(f'⏱️  音声時間: {duration:.1f} 秒')
                        break
                else:
                    print('❌ 音声データが見つかりませんでした')
            else:
                print('❌ レスポンスにコンテンツが含まれていません')
        else:
            print('❌ レスポンスに候補が含まれていません')
            
    except Exception as error:
        print(f'❌ エラー: {error}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    fixed_single_speaker_tts()