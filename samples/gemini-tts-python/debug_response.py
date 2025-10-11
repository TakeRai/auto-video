import os
import google.generativeai as genai
from dotenv import load_dotenv
import json

# 環境変数読み込み
load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')

def debug_gemini_response():
    """Gemini APIレスポンス構造をデバッグ"""
    
    # APIキー設定
    api_key = os.getenv('GEMINI_API_KEY')
    if not api_key:
        raise ValueError('GEMINI_API_KEY not found in environment variables')
    
    genai.configure(api_key=api_key)
    
    # 短いテストテキスト
    text = "こんにちは、テストです。"
    
    print('🔍 Gemini APIレスポンス構造調査...')
    print(f'テキスト: {text}')
    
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
        
        print('\n📋 レスポンス構造:')
        print(f'Type: {type(response)}')
        print(f'Dir: {[attr for attr in dir(response) if not attr.startswith("_")]}')
        
        if hasattr(response, 'candidates'):
            print(f'\nCandidates: {len(response.candidates) if response.candidates else 0}')
            
            if response.candidates and len(response.candidates) > 0:
                candidate = response.candidates[0]
                print(f'Candidate type: {type(candidate)}')
                print(f'Candidate dir: {[attr for attr in dir(candidate) if not attr.startswith("_")]}')
                
                if hasattr(candidate, 'content') and candidate.content:
                    content = candidate.content
                    print(f'Content type: {type(content)}')
                    print(f'Content dir: {[attr for attr in dir(content) if not attr.startswith("_")]}')
                    
                    if hasattr(content, 'parts') and content.parts:
                        print(f'Parts count: {len(content.parts)}')
                        
                        for i, part in enumerate(content.parts):
                            print(f'\nPart {i}:')
                            print(f'  Type: {type(part)}')
                            print(f'  Dir: {[attr for attr in dir(part) if not attr.startswith("_")]}')
                            
                            # inline_dataの詳細確認
                            if hasattr(part, 'inline_data'):
                                inline_data = part.inline_data
                                if inline_data:
                                    print(f'  Inline data type: {type(inline_data)}')
                                    print(f'  Inline data dir: {[attr for attr in dir(inline_data) if not attr.startswith("_")]}')
                                    
                                    if hasattr(inline_data, 'mime_type'):
                                        print(f'  MIME type: {inline_data.mime_type}')
                                    
                                    if hasattr(inline_data, 'data'):
                                        print(f'  Data type: {type(inline_data.data)}')
                                        print(f'  Data length: {len(inline_data.data) if inline_data.data else 0}')
                                        
                                        # 最初の数バイトを確認
                                        if inline_data.data and len(inline_data.data) > 0:
                                            first_bytes = inline_data.data[:16]
                                            print(f'  First bytes: {first_bytes.hex() if isinstance(first_bytes, bytes) else str(first_bytes)[:32]}')
                                else:
                                    print('  Inline data is None')
                            else:
                                print('  No inline_data attribute')
        
        # その他の属性も確認
        if hasattr(response, 'text'):
            try:
                text_content = response.text
                print(f'\nText content: {text_content}')
            except:
                print('\nNo text content available')
                
    except Exception as error:
        print(f'❌ エラー: {error}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    debug_gemini_response()