import os
import google.generativeai as genai
from dotenv import load_dotenv
import wave

# 環境変数読み込み
load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')

def create_wav_file(pcm_data, output_path, sample_rate=24000, channels=1, sample_width=2):
    """PCMデータをWAVファイルとして保存"""
    with wave.open(output_path, 'wb') as wav_file:
        wav_file.setnchannels(channels)        # モノラル
        wav_file.setsampwidth(sample_width)    # 16-bit
        wav_file.setframerate(sample_rate)     # 24kHz
        wav_file.writeframes(pcm_data)

def gender_multi_speaker_tts():
    """男女別マルチスピーカー美容対談TTS"""
    
    # APIキー設定
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise ValueError('GEMINI_API_KEY not found in environment variables')
    
    genai.configure(api_key=api_key)
    
    # 男女別美容対談スクリプト（音声指示を含む）
    conversation_script = """
以下は美容に関する対談です。田中（女性、明るく知的な声）と山田（男性、落ち着いた優しい声）が話します：

田中（女性の声で）: こんにちは！美容ライターの田中です。今日は話題の韓国スキンケアについて詳しくお話しします。

山田（男性の声で）: よろしくお願いします！美容アドバイザーの山田です。最近、日本でも韓国コスメが大人気ですよね。

田中（女性の声で）: そうですね。特に「ガラス肌」という言葉で表現される、つやつやで透明感のある肌への憧れが強まっています。韓国では10ステップスキンケアが基本なんです。

山田（男性の声で）: 10ステップですか！具体的にはどのような手順なのでしょうか？

田中（女性の声で）: まず、オイルクレンジング、ウォータークレンジングでダブル洗顔。次にトナー、エッセンス、セラム、アンプル、アイクリーム、モイスチャライザー、そして日中はサンスクリーンです。

山田（男性の声で）: すごく丁寧なケアですね！でも毎日続けるのは大変そう...。初心者にはどのステップから始めるのがおすすめですか？

田中（女性の声で）: 無理をせず、まずは基本の3ステップから始めましょう。洗顔、化粧水、保湿クリームです。慣れてきたら美容液やアイクリームを追加していけばいいんです。

山田（男性の声で）: なるほど！韓国コスメの中でも、特に注目すべき成分はありますか？

田中（女性の声で）: はい！ナイアシンアミド、レチノール、ビタミンC、そしてカタツムリエキスやプロポリスなどの自然由来成分も人気です。これらは美白効果や抗老化作用が期待できます。

山田（男性の声で）: 日本人の肌にも合うのでしょうか？

田中（女性の声で）: もちろんです！ただし、新しい製品を使う時は必ずパッチテストを行って、肌に合うかどうか確認することが大切ですね。美しい肌は一日にしてならず、継続が鍵です！
    """
    
    print('🎭 男女別マルチスピーカー音声生成開始...')
    print(f'📝 会話の長さ: {len(conversation_script)} 文字')
    
    try:
        # Gemini クライアント作成
        client = genai.GenerativeModel('gemini-2.5-flash-preview-tts')
        
        # 男女別TTS生成（音声指示を明確に）
        response = client.generate_content(
            conversation_script,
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
                        
                        # 男女別WAVファイルとして保存
                        output_path = f'{output_dir}/gender_beauty_conversation.wav'
                        create_wav_file(pcm_data, output_path)
                        
                        # ファイル情報
                        file_size = os.path.getsize(output_path)
                        duration = len(pcm_data) / (24000 * 2)  # 24kHz, 16-bit
                        
                        print(f'✅ 男女別美容対談音声ファイルを保存しました: {output_path}')
                        print(f'📊 ファイルサイズ: {file_size / 1024:.2f} KB')
                        print(f'⏱️  音声時間: {duration:.1f} 秒')
                        print(f'📝 文字数: {len(conversation_script)} 文字')
                        print(f'🎤 設定: 田中（女性）× 山田（男性）')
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
    gender_multi_speaker_tts()