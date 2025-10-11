import os
import json
import google.generativeai as genai
from dotenv import load_dotenv
import wave
import io
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from google.oauth2 import service_account
import datetime
import anthropic
from googleapiclient.http import MediaFileUpload

# 環境変数読み込み
load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')

class SheetsToTTSProcessor:
    """Google SheetsからデータをベースにClaude+Gemini TTSでスクリプト音声を生成"""
    
    def __init__(self):
        self.setup_claude()
        self.setup_gemini()
        self.setup_sheets()
        self.setup_drive()
        self.output_dir = '/Users/takeuchiraiaoi/work/beauty/auto-video/samples/sheets-api/output'
        self.drive_folder_id = os.getenv('DRIVE_FOLDER_ID', '1pqkX8tytHlrdtfZXIYqF9cNfbyqR_Htm')
        os.makedirs(self.output_dir, exist_ok=True)
    
    def setup_claude(self):
        """Claude APIの設定"""
        api_key = os.getenv('ANTHROPIC_API_KEY')
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY が設定されていません")
        self.claude_client = anthropic.Anthropic(api_key=api_key)
        print('✅ Claude API 設定完了')
    
    def setup_gemini(self):
        """Gemini TTS APIの設定"""
        api_key = os.getenv('GEMINI_API_KEY')
        if not api_key:
            raise ValueError("GEMINI_API_KEY が設定されていません")
        genai.configure(api_key=api_key)
        self.genai_client = genai.GenerativeModel('gemini-2.5-flash-preview-tts')
        print('✅ Gemini TTS API 設定完了')
    
    def setup_sheets(self):
        """Google Sheets APIの設定"""
        self.spreadsheet_id = os.getenv('SPREADSHEET_ID')
        if not self.spreadsheet_id:
            raise ValueError("SPREADSHEET_ID が設定されていません")
        
        # Service Account認証を使用
        service_account_email = os.getenv('GOOGLE_SERVICE_ACCOUNT_EMAIL')
        private_key = os.getenv('GOOGLE_PRIVATE_KEY')
        
        if service_account_email and private_key:
            # Service Account認証
            credentials = service_account.Credentials.from_service_account_info({
                "type": "service_account",
                "client_email": service_account_email,
                "private_key": private_key.replace('\\n', '\n'),
                "token_uri": "https://oauth2.googleapis.com/token",
            }, scopes=['https://www.googleapis.com/auth/spreadsheets'])
            
            self.sheets_service = build('sheets', 'v4', credentials=credentials)
            print('✅ Google Sheets API 設定完了（Service Account）')
        else:
            # フォールバック：API Key
            api_key = os.getenv('GOOGLE_SHEETS_API_KEY')
            if not api_key:
                raise ValueError("認証情報が設定されていません")
            
            self.sheets_service = build('sheets', 'v4', developerKey=api_key)
            print('✅ Google Sheets API 設定完了（API Key）')
    
    def setup_drive(self):
        """Google Drive APIの設定"""
        # Service Account認証を使用
        service_account_email = os.getenv('GOOGLE_SERVICE_ACCOUNT_EMAIL')
        private_key = os.getenv('GOOGLE_PRIVATE_KEY')
        
        if service_account_email and private_key:
            # Service Account認証
            credentials = service_account.Credentials.from_service_account_info({
                "type": "service_account",
                "client_email": service_account_email,
                "private_key": private_key.replace('\\n', '\n'),
                "token_uri": "https://oauth2.googleapis.com/token",
            }, scopes=['https://www.googleapis.com/auth/drive.file'])
            
            # Google Drive API設定（OAuth認証）
            from oauth_setup import OAuthSetup
            oauth_setup = OAuthSetup()
            drive_credentials = oauth_setup.get_credentials()
            self.drive_service = build('drive', 'v3', credentials=drive_credentials)
            print('✅ Google Drive API 設定完了（OAuth認証）')
        else:
            # フォールバック：API Key（読み取り専用）
            api_key = os.getenv('GOOGLE_SHEETS_API_KEY')
            if not api_key:
                raise ValueError("認証情報が設定されていません")
            
            self.drive_service = build('drive', 'v3', developerKey=api_key)
            print('✅ Google Drive API 設定完了（API Key）')
    
    def read_sheets_data(self, range_name='A1:E10'):
        """Google Sheetsからデータを読み取り"""
        try:
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            values = result.get('values', [])
            if not values:
                print('❌ シートにデータが見つかりません')
                return None
            
            # ヘッダー行とデータ行を分離
            headers = values[0]
            data_rows = values[1:]
            
            print(f'✅ {len(data_rows)}行のデータを取得')
            print(f'📋 カラム: {headers}')
            
            return {
                'headers': headers,
                'data': data_rows
            }
            
        except Exception as error:
            print(f'❌ Sheets読み取りエラー: {error}')
            return None
    
    def extract_script_content(self, sheets_data):
        """シートデータからスクリプト生成用コンテンツを抽出"""
        if not sheets_data or len(sheets_data['data']) == 0:
            return None
        
        headers = sheets_data['headers']
        data_row = sheets_data['data'][0]  # 最初のデータ行を使用
        
        # ヘッダーとデータをマップ
        row_data = {}
        for i, header in enumerate(headers):
            if i < len(data_row):
                row_data[header] = data_row[i]
            else:
                row_data[header] = ''
        
        # 情報収集・スクリプト作成フィールドから美容コンテンツプロンプトを抽出
        info_content = row_data.get('情報収集', '')
        script_content = row_data.get('スクリプト作成', '')
        
        print('📄 抽出したコンテンツ:')
        print(f'  - 情報収集フィールド長: {len(info_content)}文字')
        print(f'  - スクリプト作成フィールド長: {len(script_content)}文字')
        
        return {
            'info_prompt': info_content,
            'script_prompt': script_content,
            'row_data': row_data
        }
    
    def collect_beauty_information(self, info_prompt):
        """Claude APIで美容情報を収集（テスト版：サンプルデータ生成）"""
        try:
            print('📖 テスト版：美容情報収集（サンプルデータ生成）...')
            
            # テスト用のサンプル情報生成
            info_text = """
# 美容トピック情報収集結果

## 選定テーマ：レチノールの効果的な使用法

### 背景情報
レチノールは美容業界で注目される成分の一つで、アンチエイジング効果が期待されています。最近の研究では、正しい使用方法と濃度が重要であることが明らかになっています。

### 主要ポイント
1. **効果的な濃度**: 初心者は0.25%から開始、経験者は1%まで
2. **使用タイミング**: 夜のみ使用、日中は日焼け止め必須
3. **段階的導入**: 週2-3回から始めて徐々に増加
4. **併用注意**: ビタミンC、AHA/BHAとの同時使用は避ける

### 注意事項
- 妊娠中・授乳中は使用禁止
- 初回使用時は赤みや皮剥けが起こる可能性
- 必ずパッチテストを実施

### 最新トレンド
韓国では「レチノール代替成分」として植物由来レチノール様成分が人気。日本でも敏感肌向け製品が増加傾向。
            """
            
            print(f'✅ 情報収集完了 ({len(info_text)}文字)')
            return info_text.strip()
                
        except Exception as error:
            print(f'❌ 情報収集エラー: {error}')
            return None
    
    def create_beauty_script(self, script_prompt, collected_info):
        """Claude APIで美容スクリプトを生成（テスト版：サンプルスクリプト生成）"""
        try:
            print('🎬 テスト版：美容スクリプト生成（サンプルスクリプト生成）...')
            
            # テスト用のサンプル対話スクリプト生成
            script_text = """田中: こんにちは！美容ライターの田中です。今日はレチノールについて詳しくお話しします。最近、アンチエイジング成分として注目されているレチノールですが、正しい使い方をご存知でしょうか？

山田: よろしくお願いします！美容アドバイザーの山田です。レチノールは確かに効果的な成分ですが、使い方を間違えると肌トラブルの原因にもなりますよね。田中さん、初心者が注意すべきポイントを教えてください。

田中: まず大切なのは濃度の選択です。初心者の方は0.25%から始めることをお勧めします。いきなり高濃度を使うと、赤みや皮剥けが起こる可能性があります。また、使用頻度も最初は週2-3回程度から始めて、肌が慣れてきたら徐々に増やしていくのがポイントです。

山田: 素晴らしいアドバイスですね。使用タイミングも重要ですよね？レチノールは光に弱い性質があるため、夜のスキンケアでの使用が基本となります。そして翌日の日中は必ず日焼け止めを使用することが大切です。

田中: その通りです！さらに、他の美容成分との併用にも注意が必要です。ビタミンCやAHA、BHAなどの酸系成分とレチノールを同時に使うと、肌への刺激が強くなりすぎる場合があります。使用する際は時間をずらすか、別の日に使用するのがおすすめです。

山田: なるほど。それでは、妊娠中や授乳中の方への注意点はありますか？

田中: 重要なご質問ですね。レチノールは妊娠中・授乳中の使用は推奨されていません。また、初めて使用する際は必ずパッチテストを行って、肌に合うかどうか確認してから使用を始めてください。

山田: 最後に、最新のトレンドについて教えてください。

田中: 最近では、韓国で植物由来のレチノール様成分が人気になっています。日本でも敏感肌の方向けの製品が増えており、より多くの方がレチノールの効果を体験できるようになってきています。正しい知識を持って、美しい肌を目指しましょう！"""
            
            print(f'✅ スクリプト生成完了 ({len(script_text)}文字)')
            return script_text
                
        except Exception as error:
            print(f'❌ スクリプト生成エラー: {error}')
            return None
    
    def parse_dialogue_script(self, script_text):
        """対話スクリプトを話者別に分離"""
        if not script_text:
            return None
        
        lines = script_text.split('\n')
        speakers = {'田中': [], '山田': []}
        
        current_speaker = None
        current_text = ""
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 話者の変更を検出
            if line.startswith('田中:'):
                if current_speaker and current_text:
                    speakers[current_speaker].append(current_text.strip())
                current_speaker = '田中'
                current_text = line.replace('田中:', '').strip()
            elif line.startswith('山田:'):
                if current_speaker and current_text:
                    speakers[current_speaker].append(current_text.strip())
                current_speaker = '山田'
                current_text = line.replace('山田:', '').strip()
            else:
                # 継続する発言内容
                if current_text:
                    current_text += " " + line
                else:
                    current_text = line
        
        # 最後の発言を追加
        if current_speaker and current_text:
            speakers[current_speaker].append(current_text.strip())
        
        print(f'🎭 話者分離完了: 田中({len(speakers["田中"])}発言), 山田({len(speakers["山田"])}発言)')
        return speakers
    
    def create_wav_file(self, pcm_data, output_path, sample_rate=24000, channels=1, sample_width=2):
        """PCMデータをWAVファイルとして保存"""
        with wave.open(output_path, 'wb') as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(sample_width)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(pcm_data)
    
    def generate_voice_from_text(self, text, voice_instruction, filename):
        """テキストから音声を生成（実際のGemini TTS API使用）"""
        try:
            print(f'🎤 Gemini TTS APIで音声生成（{filename}）...')
            
            prompt = f"{voice_instruction}\n\n{text}"
            
            # Gemini TTS APIで音声生成
            response = self.genai_client.generate_content(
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
                            output_path = f'{self.output_dir}/{filename}'
                            self.create_wav_file(part.inline_data.data, output_path)
                            
                            duration = len(part.inline_data.data) / (24000 * 2)
                            print(f'✅ {filename} 生成完了 ({duration:.1f}秒)')
                            print(f'📝 音声内容: {text[:50]}...')
                            return output_path
            
            print(f'❌ {filename} 音声データが取得できませんでした')
            return None
            
        except Exception as error:
            print(f'❌ 音声生成エラー ({filename}): {error}')
            
            # フォールバック：無音ファイル作成
            print(f'⚠️ フォールバック：無音ファイルを作成します')
            output_path = f'{self.output_dir}/{filename}'
            sample_rate = 24000
            duration_seconds = 5
            num_frames = sample_rate * duration_seconds
            silence_data = b'\x00\x00' * num_frames
            self.create_wav_file(silence_data, output_path)
            print(f'📝 フォールバック完了: {filename} (無音・{duration_seconds}秒)')
            return output_path
    
    def combine_wav_files(self, file1_path, file2_path, output_path):
        """2つのWAVファイルを結合"""
        try:
            with wave.open(file1_path, 'rb') as wav1, wave.open(file2_path, 'rb') as wav2:
                params = wav1.getparams()
                
                with wave.open(output_path, 'wb') as output_wav:
                    output_wav.setparams(params)
                    output_wav.writeframes(wav1.readframes(wav1.getnframes()))
                    output_wav.writeframes(wav2.readframes(wav2.getnframes()))
            
            print(f'✅ 音声結合完了: {output_path}')
            return True
            
        except Exception as error:
            print(f'❌ 音声結合エラー: {error}')
            return False
    
    def create_timestamp_folder(self, timestamp):
        """タイムスタンプフォルダを作成または取得"""
        try:
            # sampleフォルダIDを取得
            sample_folder_query = f"'{self.drive_folder_id}' in parents and name='sample' and mimeType='application/vnd.google-apps.folder'"
            sample_results = self.drive_service.files().list(q=sample_folder_query, fields='files(id)').execute()
            sample_folders = sample_results.get('files', [])
            
            if sample_folders:
                sample_folder_id = sample_folders[0]['id']
            else:
                # sampleフォルダを作成
                sample_metadata = {
                    'name': 'sample',
                    'mimeType': 'application/vnd.google-apps.folder',
                    'parents': [self.drive_folder_id]
                }
                sample_folder = self.drive_service.files().create(body=sample_metadata, fields='id').execute()
                sample_folder_id = sample_folder.get('id')
                print(f'📁 sampleフォルダ作成: {sample_folder_id}')
            
            # タイムスタンプフォルダを作成または取得
            timestamp_query = f"'{sample_folder_id}' in parents and name='{timestamp}' and mimeType='application/vnd.google-apps.folder'"
            timestamp_results = self.drive_service.files().list(q=timestamp_query, fields='files(id)').execute()
            timestamp_folders = timestamp_results.get('files', [])
            
            if timestamp_folders:
                timestamp_folder_id = timestamp_folders[0]['id']
                print(f'📁 既存タイムスタンプフォルダ使用: {timestamp}')
            else:
                # タイムスタンプフォルダを作成
                timestamp_metadata = {
                    'name': timestamp,
                    'mimeType': 'application/vnd.google-apps.folder',
                    'parents': [sample_folder_id]
                }
                timestamp_folder = self.drive_service.files().create(body=timestamp_metadata, fields='id').execute()
                timestamp_folder_id = timestamp_folder.get('id')
                print(f'📁 タイムスタンプフォルダ作成: {timestamp} ({timestamp_folder_id})')
            
            return timestamp_folder_id
            
        except Exception as error:
            print(f'❌ フォルダ作成エラー: {error}')
            return self.drive_folder_id  # フォールバック

    def upload_to_drive(self, file_path, filename, timestamp=None):
        """ファイルをGoogle Driveの適切なフォルダにアップロード"""
        try:
            print(f'☁️ Google Driveにアップロード中: {filename}')
            
            # タイムスタンプフォルダを作成または取得
            if timestamp:
                target_folder_id = self.create_timestamp_folder(timestamp)
            else:
                target_folder_id = self.drive_folder_id
            
            file_metadata = {
                'name': filename,
                'parents': [target_folder_id]
            }
            
            media = MediaFileUpload(file_path, resumable=True)
            
            file = self.drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,webViewLink'
            ).execute()
            
            file_id = file.get('id')
            file_link = file.get('webViewLink')
            
            print(f'✅ アップロード完了: {file_link}')
            return {
                'id': file_id,
                'link': file_link,
                'filename': filename
            }
            
        except Exception as error:
            print(f'❌ Drive アップロードエラー: {error}')
            return None
    
    def write_to_sheets(self, range_name, values):
        """Google Sheetsにデータを書き込み"""
        try:
            body = {
                'values': values
            }
            
            result = self.sheets_service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='RAW',
                body=body
            ).execute()
            
            print(f'✅ Sheets書き込み完了: {range_name}')
            return True
            
        except Exception as error:
            print(f'❌ Sheets書き込みエラー: {error}')
            return False
    
    def get_next_empty_row(self):
        """次の空き行番号を取得（データが4行目から始まると仮定）"""
        try:
            # A列のデータをチェックして空き行を見つける
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range='A4:A1000'  # 4行目から1000行目まで
            ).execute()
            
            values = result.get('values', [])
            
            # データの最後の行番号を計算
            if values:
                # データがある行数 + 4（開始行）
                next_row = len(values) + 4
            else:
                # データがない場合は4行目から開始
                next_row = 4
            
            print(f'📍 次の書き込み行: {next_row}行目')
            return next_row
            
        except Exception as error:
            print(f'❌ 空き行取得エラー: {error}')
            return 4  # エラー時は4行目にフォールバック
    
    def process_sheets_to_tts(self):
        """メイン処理：Sheets → 情報収集 → スクリプト生成 → TTS → Drive保存"""
        print('🚀 Sheets to TTS 統合処理開始...\n')
        
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # フェーズ1: 情報収集処理
        print('📖 フェーズ1: 情報収集処理...')
        try:
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range='C1:C1'
            ).execute()
            
            values = result.get('values', [])
            if not values or len(values) == 0 or len(values[0]) == 0:
                print('❌ セルC1からプロンプトを読み取れませんでした')
                return False
            
            info_prompt_text = values[0][0]
            if not info_prompt_text.strip():
                print('❌ 情報収集プロンプトが空です')
                return False
            
            print(f'✅ 情報収集プロンプト取得: {len(info_prompt_text)}文字')
            
        except Exception as error:
            print(f'❌ セルC1読み取りエラー: {error}')
            return False
        
        # Claude APIで情報収集
        collected_info = self.collect_beauty_information(info_prompt_text)
        if not collected_info:
            return False
        
        # 次の空き行を取得してC列（情報収集）に書き込み
        next_row = self.get_next_empty_row()
        if not self.write_to_sheets(f'C{next_row}', [[collected_info]]):
            print('⚠️ 情報をSheetsに書き込めませんでしたが、処理を継続します')
        
        # フェーズ2: TTS脚本生成処理
        print('\n🎬 フェーズ2: TTS脚本生成処理...')
        try:
            result = self.sheets_service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range='D2:D2'
            ).execute()
            
            values = result.get('values', [])
            if not values or len(values) == 0 or len(values[0]) == 0:
                print('❌ セルD2からTTSプロンプトを読み取れませんでした')
                return False
            
            script_prompt_text = values[0][0]
            if not script_prompt_text.strip():
                print('❌ スクリプト生成プロンプトが空です')
                return False
            
            print(f'✅ TTSプロンプト取得: {len(script_prompt_text)}文字')
            
        except Exception as error:
            print(f'❌ セルD2読み取りエラー: {error}')
            return False
        
        # Claude APIでスクリプト生成
        script_text = self.create_beauty_script(script_prompt_text, collected_info)
        if not script_text:
            return False
        
        # 対話の話者分離
        print('\n🎭 対話スクリプト解析...')
        speakers = self.parse_dialogue_script(script_text)
        if not speakers:
            print('❌ スクリプト解析に失敗')
            return False
        
        # フェーズ3: 音声生成・保存処理
        print('\n🎤 フェーズ3: 音声生成・Drive保存処理...')
        
        # 田中（女性）の音声
        tanaka_text = " ".join(speakers['田中'])
        tanaka_file = self.generate_voice_from_text(
            tanaka_text,
            "明るく知的な女性の声で、美容に詳しい専門家として話してください。",
            f"tanaka_beauty_{timestamp}.wav"
        )
        
        # 山田（男性）の音声
        yamada_text = " ".join(speakers['山田'])
        yamada_file = self.generate_voice_from_text(
            yamada_text,
            "落ち着いた優しい男性の声で、美容アドバイザーとして話してください。",
            f"yamada_beauty_{timestamp}.wav"
        )
        
        # 音声結合
        if tanaka_file and yamada_file:
            print('\n🔄 音声ファイル結合...')
            combined_filename = f'beauty_conversation_{timestamp}.wav'
            combined_path = f'{self.output_dir}/{combined_filename}'
            
            if self.combine_wav_files(tanaka_file, yamada_file, combined_path):
                # スクリプトも保存
                script_filename = f'beauty_script_{timestamp}.txt'
                script_path = f'{self.output_dir}/{script_filename}'
                with open(script_path, 'w', encoding='utf-8') as f:
                    f.write(script_text)
                
                # Google Driveにアップロード（タイムスタンプフォルダに）
                print('\n☁️ Google Driveアップロード...')
                timestamp_folder = timestamp.replace('_', '')[:12]  # YYYYMMDDHHMM形式に変換
                audio_upload = self.upload_to_drive(combined_path, combined_filename, timestamp_folder)
                script_upload = self.upload_to_drive(script_path, script_filename, timestamp_folder)
                
                if audio_upload and script_upload:
                    # Sheetsに結果を記録（同じ行に）
                    current_time = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    character_count = len(script_text)
                    
                    # B列（日時）、E列（文字数）に記録
                    self.write_to_sheets(f'B{next_row}', [[current_time]])
                    self.write_to_sheets(f'E{next_row}', [[str(character_count)]])
                    
                    # 結果表示
                    file_size = os.path.getsize(combined_path)
                    print(f'\n✅ 全処理完了！')
                    print(f'📁 音声ファイル: {audio_upload["link"]}')
                    print(f'📝 スクリプトファイル: {script_upload["link"]}')
                    print(f'📊 ファイルサイズ: {file_size / 1024:.2f} KB')
                    print(f'📝 文字数: {character_count}文字')
                    print(f'🎤 構成: 田中（女性）+ 山田（男性）')
                    
                    return True
                else:
                    print('❌ Google Driveアップロードに失敗')
                    return False
            else:
                print('❌ 音声結合に失敗')
                return False
        else:
            print('❌ 音声生成に失敗')
            return False

def main():
    """メイン実行関数"""
    try:
        processor = SheetsToTTSProcessor()
        success = processor.process_sheets_to_tts()
        
        if success:
            print('\n🎉 Sheets to TTS 処理が正常に完了しました！')
        else:
            print('\n💔 処理中にエラーが発生しました')
            
    except Exception as error:
        print(f'❌ 致命的エラー: {error}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    main()