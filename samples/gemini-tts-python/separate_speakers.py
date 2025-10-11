import os
import google.generativeai as genai
from dotenv import load_dotenv
import wave
import io

# 環境変数読み込み
load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')

def create_wav_file(pcm_data, output_path, sample_rate=24000, channels=1, sample_width=2):
    """PCMデータをWAVファイルとして保存"""
    with wave.open(output_path, 'wb') as wav_file:
        wav_file.setnchannels(channels)        # モノラル
        wav_file.setsampwidth(sample_width)    # 16-bit
        wav_file.setframerate(sample_rate)     # 24kHz
        wav_file.writeframes(pcm_data)

def combine_wav_files(file1_path, file2_path, output_path):
    """2つのWAVファイルを結合"""
    with wave.open(file1_path, 'rb') as wav1, wave.open(file2_path, 'rb') as wav2:
        # パラメータを取得
        params = wav1.getparams()
        
        # 出力ファイルを作成
        with wave.open(output_path, 'wb') as output_wav:
            output_wav.setparams(params)
            
            # ファイル1のデータを書き込み
            output_wav.writeframes(wav1.readframes(wav1.getnframes()))
            
            # ファイル2のデータを書き込み
            output_wav.writeframes(wav2.readframes(wav2.getnframes()))

def generate_single_voice(text, voice_instruction, filename):
    """単一の音声を生成"""
    api_key = os.getenv('GEMINI_API_KEY')
    genai.configure(api_key=api_key)
    
    client = genai.GenerativeModel('gemini-2.5-flash-preview-tts')
    
    # 音声指示を含むプロンプト
    prompt = f"{voice_instruction}\n\n{text}"
    
    response = client.generate_content(
        prompt,
        generation_config={
            "response_modalities": ["AUDIO"]
        }
    )
    
    if response.candidates and len(response.candidates) > 0:
        candidate = response.candidates[0]
        if candidate.content and candidate.content.parts:
            for part in candidate.content.parts:
                if hasattr(part, 'inline_data') and part.inline_data:
                    output_dir = '/Users/takeuchiraiaoi/work/beauty/auto-video/samples/gemini-tts-python/output'
                    os.makedirs(output_dir, exist_ok=True)
                    
                    output_path = f'{output_dir}/{filename}'
                    create_wav_file(part.inline_data.data, output_path)
                    
                    duration = len(part.inline_data.data) / (24000 * 2)
                    print(f'✅ {filename} 生成完了 ({duration:.1f}秒)')
                    return output_path
    return None

def separate_speakers_tts():
    """話者を分けて音声生成し、結合"""
    
    print('🎭 話者分離マルチスピーカー音声生成開始...')
    
    # 女性話者のセリフ
    female_lines = [
        "こんにちは！美容ライターの田中です。今日は話題の韓国スキンケアについて詳しくお話しします。",
        "そうですね。特に「ガラス肌」という言葉で表現される、つやつやで透明感のある肌への憧れが強まっています。韓国では10ステップスキンケアが基本なんです。",
        "まず、オイルクレンジング、ウォータークレンジングでダブル洗顔。次にトナー、エッセンス、セラム、アンプル、アイクリーム、モイスチャライザー、そして日中はサンスクリーンです。",
        "無理をせず、まずは基本の3ステップから始めましょう。洗顔、化粧水、保湿クリームです。慣れてきたら美容液やアイクリームを追加していけばいいんです。",
        "はい！ナイアシンアミド、レチノール、ビタミンC、そしてカタツムリエキスやプロポリスなどの自然由来成分も人気です。これらは美白効果や抗老化作用が期待できます。",
        "もちろんです！ただし、新しい製品を使う時は必ずパッチテストを行って、肌に合うかどうか確認することが大切ですね。美しい肌は一日にしてならず、継続が鍵です！"
    ]
    
    # 男性話者のセリフ
    male_lines = [
        "よろしくお願いします！美容アドバイザーの山田です。最近、日本でも韓国コスメが大人気ですよね。",
        "10ステップですか！具体的にはどのような手順なのでしょうか？",
        "すごく丁寧なケアですね！でも毎日続けるのは大変そう...。初心者にはどのステップから始めるのがおすすめですか？",
        "なるほど！韓国コスメの中でも、特に注目すべき成分はありますか？",
        "日本人の肌にも合うのでしょうか？"
    ]
    
    try:
        output_dir = '/Users/takeuchiraiaoi/work/beauty/auto-video/samples/gemini-tts-python/output'
        os.makedirs(output_dir, exist_ok=True)
        
        # 女性の音声を生成
        print('\n👩 女性話者（田中）の音声を生成中...')
        female_text = " ".join(female_lines)
        female_file = generate_single_voice(
            female_text,
            "明るく知的な女性の声で、美容に詳しい専門家として話してください。",
            "female_speaker.wav"
        )
        
        # 男性の音声を生成
        print('\n👨 男性話者（山田）の音声を生成中...')
        male_text = " ".join(male_lines)
        male_file = generate_single_voice(
            male_text,
            "落ち着いた優しい男性の声で、美容アドバイザーとして話してください。",
            "male_speaker.wav"
        )
        
        if female_file and male_file:
            print('\n🔄 音声ファイルを結合中...')
            combined_path = f'{output_dir}/combined_conversation.wav'
            combine_wav_files(female_file, male_file, combined_path)
            
            # ファイル情報
            file_size = os.path.getsize(combined_path)
            print(f'\n✅ 結合音声ファイルを保存しました: {combined_path}')
            print(f'📊 ファイルサイズ: {file_size / 1024:.2f} KB')
            print(f'🎤 構成: 女性話者 + 男性話者')
        else:
            print('❌ 音声生成に失敗しました')
            
    except Exception as error:
        print(f'❌ エラー: {error}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    separate_speakers_tts()