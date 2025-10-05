
# 美容YouTube自動化プロジェクト（複数チャンネル運用）

## ゴール
- スプレッドシートを司令塔に、美容系動画（成分解説・比較・ニュース要約）を**完全自動生成**する。
- 複数チャンネル（例：beauty-main, beauty-mens, beauty-shorts, beauty-derm）を並列運用。

## 参考記事
- [『あなたもAIで簡単に稼げる！！』に蹴りを入れるまで。〜YouTube動画自動生成までの道のり](https://zenn.dev/xtm_blog/articles/da1eba90525f91)

## やること
1. **Render or GCP** で実行基盤を構築  
   - Cron/Worker（Render）または Cloud Run Jobs + Scheduler（GCP）
2. **スプレッドシート設計**  
   - `channel_id | topic | prompt_* | assets_dir | audio_url | srt_url | video_url | thumb_url | title | description | tags | status | yt_video_id | scheduled_at`
   - `channel_id` 列で複数チャンネルを一元管理
3. **チャンネル別設定JSON**  
   - トーン、視聴者層、声色、動画尺、サムネ文言、公開時間を切替可能にする
4. **パイプライン（1動画）**  
   5. 検索・要約（LLM）  
   6. 台本生成（LLM）  
   7. 音声生成（TTS：ElevenLabs/VOICEVOX）  
   8. 字幕生成（STT+アラインメント）  
   9. 動画合成（FFmpeg）  
   10. サムネ生成（テンプレ or 画像AI）  
   11. メタデータ生成（タイトル・説明・タグ）  
   12. YouTube APIで予約投稿  
   13. Slack通知
14. **YouTube OAuth認証**  
   - 複数チャンネルのリフレッシュトークンを `.env` にJSON形式で管理
6. **スケジューリング例**  
   - beauty-main：07:30（長尺）  
   - beauty-mens：12:00（長尺）  
   - beauty-shorts：18:00（Shorts×2）  
   - beauty-derm：不定期（審査付き）
7. **エラーハンドリング**  
   - ステップごとにチェックポイント保存  
   - 失敗時はSlack通知＋再実行ボタン  
   - チャンネルごとにブレーカー設定（連続失敗で停止）

## 短期ToDo
- [ ] チャンネル一覧を確定  
- [ ] Sheetsに `channel_id` 列を追加  
- [ ] 各チャンネルのOAuthトークン取得 → `.env` に格納  
- [ ] 最初の4本（各チャンネル1本）を試作し、負荷・コストを計測


　---
　あれ、note記事もAIで大量運用すれば良いのではないか。