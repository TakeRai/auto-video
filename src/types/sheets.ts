export interface SpreadsheetInfo {
  title: string;
  sheets: SheetInfo[];
}

export interface SheetInfo {
  id: number;
  title: string;
  gridProperties: {
    rowCount: number;
    columnCount: number;
  };
}

export interface TopicData {
  'タイトル（日本語）': string;
  'スラッグ': string;
  'カテゴリ': string;
  '要約': string;
  '新規性スコア': string;
  '信頼性スコア': string;
  '永続性スコア': string;
  'リスクフラグ': string;
  'ソースURL1': string;
  'ソースURL2': string;
  'ソースURL3': string;
  'キーワード': string;
  '現在の関連性理由': string;
  'ステータス': string;
  '台本': string;
  '音声ファイルパス': string;
  '動画ファイルパス': string;
  '作成日時': string;
}

export interface SheetsConfig {
  spreadsheetId: string;
  apiKey?: string;
  serviceAccountEmail?: string;
  privateKey?: string;
}