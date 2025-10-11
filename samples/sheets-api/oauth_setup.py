import os
import json
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
import pickle

class OAuthSetup:
    """OAuth認証のセットアップクラス"""
    
    def __init__(self):
        # .envファイルからOAuth認証情報を読み込み
        from dotenv import load_dotenv
        load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')
        
        self.client_id = os.getenv('OAUTH_CLIENT_ID')
        self.client_secret = os.getenv('OAUTH_CLIENT_SECRET')
        self.project_id = os.getenv('OAUTH_PROJECT_ID')
        self.token_path = '/Users/takeuchiraiaoi/work/beauty/auto-video/samples/sheets-api/token.pickle'
        self.scopes = [
            'https://www.googleapis.com/auth/drive.file',
            'https://www.googleapis.com/auth/spreadsheets'
        ]
    
    def get_credentials(self):
        """OAuth認証を行い、credentialsを取得"""
        creds = None
        
        # 既存のトークンをチェック
        if os.path.exists(self.token_path):
            with open(self.token_path, 'rb') as token:
                creds = pickle.load(token)
        
        # 認証が無効または存在しない場合
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                # リフレッシュを試行
                creds.refresh(Request())
            else:
                # 新規認証フロー（.envから認証情報を使用）
                client_config = {
                    "installed": {
                        "client_id": self.client_id,
                        "client_secret": self.client_secret,
                        "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                        "token_uri": "https://oauth2.googleapis.com/token",
                        "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                        "redirect_uris": ["http://localhost"]
                    }
                }
                flow = Flow.from_client_config(client_config, self.scopes)
                flow.redirect_uri = 'http://localhost'
                
                auth_url, _ = flow.authorization_url(prompt='consent')
                
                print('以下のURLをブラウザで開いて認証してください:')
                print(auth_url)
                print()
                code = input('認証コードを入力してください: ')
                
                flow.fetch_token(code=code)
                creds = flow.credentials
            
            # トークンを保存
            with open(self.token_path, 'wb') as token:
                pickle.dump(creds, token)
        
        return creds
    
    def test_services(self):
        """OAuth認証後のサービステスト"""
        try:
            creds = self.get_credentials()
            
            # Sheets APIテスト
            sheets_service = build('sheets', 'v4', credentials=creds)
            print('✅ Google Sheets API接続成功')
            
            # Drive APIテスト
            drive_service = build('drive', 'v3', credentials=creds)
            print('✅ Google Drive API接続成功')
            
            # Drive フォルダアクセステスト
            folder_id = os.getenv('DRIVE_FOLDER_ID')
            try:
                folder_info = drive_service.files().get(fileId=folder_id).execute()
                print(f'✅ 指定フォルダアクセス成功: {folder_info["name"]}')
                return True
            except Exception as folder_error:
                print(f'❌ フォルダアクセスエラー: {folder_error}')
                return False
                
        except Exception as error:
            print(f'❌ OAuth認証エラー: {error}')
            return False

def main():
    """OAuth設定のメイン処理"""
    print('🔐 OAuth認証セットアップ開始...')
    print('.envファイルから認証情報を読み込みます...')
    
    oauth_setup = OAuthSetup()
    
    if oauth_setup.test_services():
        print('\n🎉 OAuth認証セットアップ完了！')
        print('これで個人DriveアカウントでGoogle Driveアップロードが可能になりました。')
    else:
        print('\n❌ OAuth認証セットアップに失敗しました')

if __name__ == '__main__':
    main()