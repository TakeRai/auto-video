# タスクトラッカー（高レベル要件 → 実装タスク）

- 管理方針: Markdown表で管理。必要に応じて列を追加/更新。
- ステータス規約: Backlog / In Progress / Blocked / Done
- 優先度規約: P0=最重要, P1=高, P2=中, P3=低
- 目標時期: 暫定（調整前提）

| ID    | Category      | Task                     | Details                                                | Status  | Priority | Target   | Depends      | Notes           |
| ----- | ------------- | ------------------------ | ------------------------------------------------------ | ------- | -------- | -------- | ------------ | --------------- |
| T-001 | Setup         | Repo scaffold (Node+TS)  | Node 20, TypeScript, npm 初期化                           | Backlog | P0       | Week 1   |              |                 |
| T-002 | Setup         | tsconfig/ESLint/Prettier | 型/品質整備（最小設定）                                           | Backlog | P2       | Week 1   | T-001        | 任意で後回し可         |
| T-003 | Config        | .env.example + loader    | dotenv, `config.ts` 実装                                 | Backlog | P0       | Week 1   | T-001        |                 |
| T-004 | Config        | Channel JSON templates   | beauty-main/mens/shorts/derm                           | Backlog | P0       | Week 1   | T-001        |                 |
| T-005 | CLI           | CLI skeleton             | `run-one`, `run-batch`                                 | Backlog | P0       | Week 1   | T-001        |                 |
| T-006 | Pipeline      | Step stubs               | script/tts/stt/subtitle/compose/metadata/upload/notify | Backlog | P0       | Week 1   | T-005        |                 |
| T-007 | Sheets        | Google Sheets IO         | read row/update status/append logs                     | Backlog | P0       | Week 1-2 | T-003        |                 |
| T-008 | YouTube       | OAuth multi-channel      | refresh_token管理(JSON), ブランドch対応                        | Backlog | P0       | Week 2   | T-003        | 認可フロー要ドキュメント    |
| T-009 | TTS           | ElevenLabs integration   | voice選択/話速/音量/無音整形                                     | Backlog | P0       | Week 2   | T-003        | APIキー要          |
| T-010 | STT           | Whisper API integration  | 音声→テキスト（日本語）                                           | Backlog | P1       | Week 2   | T-003        | コスト検証要          |
| T-011 | Subtitles     | アライン/タイムコード              | SRT/WEBVTT出力、句読点整形                                     | Backlog | P1       | Week 2   | T-010        |                 |
| T-012 | Video         | FFmpeg合成テンプレ             | 背景/BGM/SE/解像度/ノーマライズ                                   | Backlog | P0       | Week 2   | T-006        | Dockerにffmpeg導入 |
| T-013 | Thumbnail     | テンプレ生成                   | 文字/色/写真差替の最小機能                                         | Backlog | P2       | Week 2-3 |              | 初期は静的テンプレ       |
| T-014 | Metadata      | タイトル/説明/タグ生成             | チャンネル方針に合わせるルール                                        | Backlog | P1       | Week 2   |              |                 |
| T-015 | Outputs       | 成果物保存構成                  | `outputs/{channel}/{job}`                              | Backlog | P0       | Week 1   | T-001        |                 |
| T-016 | Orchestration | ジョブ制御/リトライ/ブレーカー         | ステップごとにチェックポイント                                        | Backlog | P1       | Week 2-3 | T-005        |                 |
| T-017 | Deploy        | Dockerfile               | Node+FFmpegベース                                         | Backlog | P0       | Week 1-2 | T-001        |                 |
| T-018 | Deploy        | Render設定                 | render.yaml, Worker/Cron                               | Backlog | P0       | Week 2   | T-017        |                 |
| T-019 | Ops           | ログ/メトリクス                 | 失敗時の原因特定に必要最低限                                         | Backlog | P1       | Week 2-3 |              |                 |
| T-020 | Notify        | 通知プレースホルダ                | Slack/Webhookは後日                                       | Backlog | P3       | Week 3   |              |                 |
| T-021 | Demo          | サンプルアセット/デモジョブ           | 1本を end-to-end で通す                                     | Backlog | P0       | Week 2   | T-006..T-014 |                 |
| T-022 | Docs          | セットアップ/OAuth手順           | 初期導入の手順書                                               | Backlog | P1       | Week 1-2 | T-001..T-004 |                 |
| T-023 | Security      | Secrets管理方針              | Render環境変数/権限最小化                                       | Backlog | P1       | Week 1-2 |              |                 |
| T-024 | CLI           | resume/retry/upload-only | 障害復旧/部分実行                                              | Backlog | P2       | Week 3   | T-016        |                 |

## メモ
- 当面はMVP優先（T-001〜T-007, T-012, T-017〜T-018, T-021）。
- 依存関係は暫定。進行に応じて更新します。
