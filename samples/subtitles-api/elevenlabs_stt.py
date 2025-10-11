#!/usr/bin/env python3
"""
ElevenLabs Speech-to-Text API統合システム
Issue #6: 字幕生成(Speech to Text) - ElevenLabs API
"""

import os
import json
import time
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from elevenlabs import ElevenLabs
from dotenv import load_dotenv

class ElevenLabsSTT:
    """ElevenLabs Speech-to-Text APIクライアント"""
    
    def __init__(self):
        # .envファイルから環境変数を読み込み
        load_dotenv('/Users/takeuchiraiaoi/work/beauty/auto-video/.env')
        
        self.api_key = os.getenv('ELEVENLABS_API_KEY')
        if not self.api_key:
            raise ValueError("ELEVENLABS_API_KEY が設定されていません")
        
        # ElevenLabs クライアント初期化
        self.client = ElevenLabs(api_key=self.api_key)
        
        # 出力ディレクトリの設定
        self.output_dir = Path(__file__).parent / "output"
        self.output_dir.mkdir(exist_ok=True)
        
        print("✅ ElevenLabs STT API 設定完了")
    
    def transcribe_audio(
        self, 
        audio_file_path: str,
        language_code: str = "ja",
        diarize: bool = True,
        tag_audio_events: bool = True
    ) -> Dict:
        """
        音声ファイルをテキストに変換
        
        Args:
            audio_file_path: 音声ファイルのパス
            language_code: 言語コード (デフォルト: ja)
            diarize: 話者識別を有効にするか
            tag_audio_events: 音声イベント（笑い声など）を検出するか
            
        Returns:
            transcription: 文字起こし結果
        """
        # ファイル存在確認
        if not os.path.exists(audio_file_path):
            raise FileNotFoundError(f"音声ファイルが見つかりません: {audio_file_path}")
        
        try:
            print(f"🎤 ElevenLabs STT API で音声ファイルを文字起こし中...")
            print(f"📁 ファイル: {os.path.basename(audio_file_path)}")
            print(f"🌍 言語: {language_code}")
            print(f"👥 話者識別: {'有効' if diarize else '無効'}")
            
            # API呼び出し（ElevenLabs v2 SDK使用）
            with open(audio_file_path, 'rb') as audio_file:
                transcription = self.client.speech_to_text.convert(
                    file=audio_file,
                    model_id="scribe_v1",
                    language_code=language_code,
                    diarize=diarize,
                    tag_audio_events=tag_audio_events
                )
            
            # レスポンスの処理
            if hasattr(transcription, 'text'):
                result = {
                    'text': transcription.text,
                    'language_code': getattr(transcription, 'language_code', language_code),
                    'words': []
                }
                
                # 単語レベルの詳細があれば追加
                if hasattr(transcription, 'words') and transcription.words:
                    result['words'] = [
                        {
                            'text': word.text,
                            'start_time': getattr(word, 'start_time', 0),
                            'end_time': getattr(word, 'end_time', 0),
                            'speaker_id': getattr(word, 'speaker_id', 'speaker_1')
                        }
                        for word in transcription.words
                    ]
                
                print(f"✅ 文字起こし完了")
                print(f"📝 文字数: {len(result.get('text', ''))}文字")
                
                return result
            else:
                print(f"❌ 無効なレスポンス形式")
                return None
                
        except Exception as e:
            print(f"❌ 文字起こしエラー: {e}")
            return None
    
    def format_to_srt(self, transcription: Dict, output_filename: str = None) -> str:
        """
        文字起こし結果をSRT字幕形式に変換
        
        Args:
            transcription: ElevenLabsからの文字起こし結果
            output_filename: 出力ファイル名（省略時は自動生成）
            
        Returns:
            srt_file_path: 生成されたSRTファイルのパス
        """
        if not transcription or 'words' not in transcription:
            print("❌ 有効な文字起こしデータがありません")
            return None
        
        # ファイル名の生成
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"subtitle_{timestamp}.srt"
        
        srt_file_path = self.output_dir / output_filename
        
        # SRT形式の生成
        srt_content = []
        subtitle_index = 1
        
        words = transcription['words']
        
        # 文章ごとにグループ化（句読点で区切り）
        sentences = self._group_words_into_sentences(words)
        
        for sentence in sentences:
            if not sentence:
                continue
                
            start_time = sentence[0].get('start_time', 0)
            end_time = sentence[-1].get('end_time', start_time + 2)
            
            # 話者情報を取得
            speaker_id = sentence[0].get('speaker_id', 'speaker_1')
            speaker_name = self._get_speaker_name(speaker_id)
            
            # テキストを結合
            text = ' '.join([word.get('text', '') for word in sentence])
            
            # SRT形式のエントリを作成
            srt_entry = f"{subtitle_index}\n"
            srt_entry += f"{self._format_srt_time(start_time)} --> {self._format_srt_time(end_time)}\n"
            srt_entry += f"{speaker_name}: {text}\n\n"
            
            srt_content.append(srt_entry)
            subtitle_index += 1
        
        # ファイルに書き込み
        try:
            with open(srt_file_path, 'w', encoding='utf-8') as f:
                f.write(''.join(srt_content))
            
            print(f"✅ SRT字幕ファイル生成完了: {srt_file_path}")
            print(f"📊 字幕数: {subtitle_index - 1}個")
            
            return str(srt_file_path)
            
        except Exception as e:
            print(f"❌ SRTファイル生成エラー: {e}")
            return None
    
    def _group_words_into_sentences(self, words: List[Dict]) -> List[List[Dict]]:
        """単語を文章ごとにグループ化"""
        sentences = []
        current_sentence = []
        
        for word in words:
            current_sentence.append(word)
            
            # 句読点や文末で文章を区切る
            text = word.get('text', '')
            if text.endswith(('。', '！', '？', '.', '!', '?')) or len(current_sentence) >= 10:
                sentences.append(current_sentence)
                current_sentence = []
        
        # 残りの単語があれば追加
        if current_sentence:
            sentences.append(current_sentence)
        
        return sentences
    
    def _get_speaker_name(self, speaker_id: str) -> str:
        """話者IDから話者名を取得"""
        speaker_mapping = {
            'speaker_0': '田中',
            'speaker_1': '田中', 
            'speaker_2': '山田',
            'speaker_3': '山田'
        }
        return speaker_mapping.get(speaker_id, '話者')
    
    def _format_srt_time(self, seconds: float) -> str:
        """秒数をSRT時間形式(HH:MM:SS,mmm)に変換"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = int(seconds % 60)
        millisecs = int((seconds % 1) * 1000)
        
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millisecs:03d}"
    
    def save_transcription_json(self, transcription: Dict, filename: str = None) -> str:
        """文字起こし結果をJSONファイルとして保存"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"transcription_{timestamp}.json"
        
        json_file_path = self.output_dir / filename
        
        try:
            with open(json_file_path, 'w', encoding='utf-8') as f:
                json.dump(transcription, f, ensure_ascii=False, indent=2)
            
            print(f"✅ 文字起こしJSONファイル保存完了: {json_file_path}")
            return str(json_file_path)
            
        except Exception as e:
            print(f"❌ JSONファイル保存エラー: {e}")
            return None

def main():
    """メイン処理"""
    print("🎬 ElevenLabs 字幕生成システム開始...")
    
    try:
        # ElevenLabs STT クライアント初期化
        stt_client = ElevenLabsSTT()
        
        # テスト用: Issue #5で生成された音声ファイルを使用
        # 実際のファイルパスは後で設定
        test_audio_file = "/Users/takeuchiraiaoi/work/beauty/auto-video/samples/sheets-api/output/beauty_conversation_20251007_211155.wav"
        
        if os.path.exists(test_audio_file):
            print(f"🎵 テスト音声ファイルを使用: {os.path.basename(test_audio_file)}")
            
            # 文字起こし実行
            transcription = stt_client.transcribe_audio(
                audio_file_path=test_audio_file,
                language_code="ja",
                diarize=True,
                tag_audio_events=True
            )
            
            if transcription:
                # JSON保存
                json_path = stt_client.save_transcription_json(transcription)
                
                # SRT字幕生成
                srt_path = stt_client.format_to_srt(transcription)
                
                if srt_path:
                    print(f"\n🎉 字幕生成完了!")
                    print(f"📁 SRTファイル: {srt_path}")
                    print(f"📁 JSONファイル: {json_path}")
                else:
                    print("❌ SRT字幕生成に失敗")
            else:
                print("❌ 文字起こしに失敗")
        else:
            print(f"⚠️  テスト音声ファイルが見つかりません: {test_audio_file}")
            print("まずはIssue #5で音声ファイルを生成してください")
            
    except Exception as e:
        print(f"❌ エラーが発生しました: {e}")

if __name__ == "__main__":
    main()