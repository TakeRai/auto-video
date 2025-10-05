import { google, sheets_v4 } from 'googleapis';
import dotenv from 'dotenv';
import type { SpreadsheetInfo, SheetInfo, TopicData, SheetsConfig } from '../types/sheets.js';

dotenv.config({ path: '.env' });

export class SheetsClient {
  private sheets: sheets_v4.Sheets | null = null;
  private spreadsheetId: string;
  private config: SheetsConfig;

  constructor(config?: Partial<SheetsConfig>) {
    this.config = {
      spreadsheetId: config?.spreadsheetId || process.env.SPREADSHEET_ID || '',
      apiKey: config?.apiKey || process.env.GOOGLE_SHEETS_API_KEY,
      serviceAccountEmail: config?.serviceAccountEmail || process.env.GOOGLE_SERVICE_ACCOUNT_EMAIL,
      privateKey: config?.privateKey || process.env.GOOGLE_PRIVATE_KEY,
    };

    this.spreadsheetId = this.config.spreadsheetId;
    this.init();
  }

  private init(): void {
    try {
      // API Key を使用した認証（読み取り専用）
      if (this.config.apiKey) {
        this.sheets = google.sheets({
          version: 'v4',
          auth: this.config.apiKey
        });
      }
      // Service Account を使用した認証（読み書き可能）
      else if (this.config.serviceAccountEmail && this.config.privateKey) {
        const auth = new google.auth.GoogleAuth({
          credentials: {
            client_email: this.config.serviceAccountEmail,
            private_key: this.config.privateKey.replace(/\\n/g, '\n'),
          },
          scopes: ['https://www.googleapis.com/auth/spreadsheets'],
        });
        
        this.sheets = google.sheets({ version: 'v4', auth });
      } else {
        throw new Error('Google Sheets API認証情報が設定されていません');
      }
    } catch (error) {
      console.error('Google Sheets API初期化エラー:', error);
      throw error;
    }
  }

  /**
   * 指定範囲のセルデータを読み取り
   */
  async readRange(range: string): Promise<string[][]> {
    if (!this.sheets) {
      throw new Error('Sheets client が初期化されていません');
    }

    try {
      const response = await this.sheets.spreadsheets.values.get({
        spreadsheetId: this.spreadsheetId,
        range: range,
      });

      return response.data.values || [];
    } catch (error) {
      console.error('セル読み取りエラー:', error);
      throw error;
    }
  }

  /**
   * 単一セルの値を読み取り
   */
  async readCell(cell: string): Promise<string> {
    try {
      const values = await this.readRange(cell);
      return values[0]?.[0] || '';
    } catch (error) {
      console.error('単一セル読み取りエラー:', error);
      throw error;
    }
  }

  /**
   * 指定範囲のデータをオブジェクト形式で取得（1行目をヘッダーとして使用）
   */
  async readAsObjects<T = Record<string, string>>(range: string): Promise<T[]> {
    try {
      const values = await this.readRange(range);
      
      if (values.length === 0) return [];
      
      const headers = values[0];
      const rows = values.slice(1);
      
      return rows.map(row => {
        const obj: Record<string, string> = {};
        headers.forEach((header, index) => {
          obj[header] = row[index] || '';
        });
        return obj as T;
      });
    } catch (error) {
      console.error('オブジェクト形式読み取りエラー:', error);
      throw error;
    }
  }

  /**
   * トピックデータを取得
   */
  async getTopicData(range: string = 'A1:S100'): Promise<TopicData[]> {
    return this.readAsObjects<TopicData>(range);
  }

  /**
   * 指定範囲にデータを書き込み
   */
  async writeRange(range: string, values: string[][]): Promise<void> {
    if (!this.sheets) {
      throw new Error('Sheets client が初期化されていません');
    }

    try {
      await this.sheets.spreadsheets.values.update({
        spreadsheetId: this.spreadsheetId,
        range: range,
        valueInputOption: 'RAW',
        requestBody: {
          values: values,
        },
      });
    } catch (error) {
      console.error('セル書き込みエラー:', error);
      throw error;
    }
  }

  /**
   * 単一セルに値を書き込み
   */
  async writeCell(cell: string, value: string): Promise<void> {
    await this.writeRange(cell, [[value]]);
  }

  /**
   * スプレッドシートの基本情報を取得
   */
  async getSpreadsheetInfo(): Promise<SpreadsheetInfo> {
    if (!this.sheets) {
      throw new Error('Sheets client が初期化されていません');
    }

    try {
      const response = await this.sheets.spreadsheets.get({
        spreadsheetId: this.spreadsheetId,
      });

      return {
        title: response.data.properties?.title || '',
        sheets: response.data.sheets?.map(sheet => ({
          id: sheet.properties?.sheetId || 0,
          title: sheet.properties?.title || '',
          gridProperties: {
            rowCount: sheet.properties?.gridProperties?.rowCount || 0,
            columnCount: sheet.properties?.gridProperties?.columnCount || 0
          }
        })) || []
      };
    } catch (error) {
      console.error('スプレッドシート情報取得エラー:', error);
      throw error;
    }
  }
}

export default SheetsClient;