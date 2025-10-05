import SheetsClient from './lib/sheets.js';
import type { TopicData } from './types/sheets.js';

async function testSheetsAPI(): Promise<void> {
  try {
    console.log('🔄 Google Sheets API テスト開始...\n');
    
    const client = new SheetsClient();
    
    // 1. スプレッドシートの基本情報を取得
    console.log('📋 スプレッドシート情報を取得中...');
    const info = await client.getSpreadsheetInfo();
    console.log('📊 タイトル:', info.title);
    console.log('📑 シート一覧:');
    info.sheets.forEach(sheet => {
      console.log(`  - ${sheet.title} (${sheet.gridProperties.rowCount}x${sheet.gridProperties.columnCount})`);
    });
    console.log();
    
    // 2. 単一セルの読み取りテスト
    console.log('🔍 単一セル読み取りテスト...');
    const cellA1 = await client.readCell('A1');
    console.log('A1セルの値:', cellA1);
    console.log();
    
    // 3. 範囲読み取りテスト
    console.log('📖 範囲読み取りテスト (A1:E5)...');
    const range = await client.readRange('A1:E5');
    console.log('取得したデータ:');
    range.forEach((row, index) => {
      console.log(`  行${index + 1}:`, row);
    });
    console.log();
    
    // 4. ヘッダー付きデータの読み取りテスト
    console.log('🗂️  オブジェクト形式読み取りテスト...');
    const objects = await client.readAsObjects('A1:E10');
    console.log('取得したオブジェクト数:', objects.length);
    if (objects.length > 0) {
      console.log('最初のレコード:', objects[0]);
      console.log('利用可能なキー:', Object.keys(objects[0]));
    }
    console.log();
    
    // 5. 型安全なトピックデータ取得テスト
    console.log('🎯 型安全トピックデータ取得テスト...');
    const topicData = await client.getTopicData('A1:S10');
    console.log('取得したトピック数:', topicData.length);
    
    if (topicData.length > 0) {
      const firstTopic = topicData[0];
      console.log('最初のトピック:');
      console.log('  - タイトル:', firstTopic['タイトル（日本語）']);
      console.log('  - カテゴリ:', firstTopic['カテゴリ']);
      console.log('  - 要約:', firstTopic['要約']?.substring(0, 100) + '...');
      console.log('  - ステータス:', firstTopic['ステータス']);
    }
    
    console.log('\n✅ テスト完了！');
    
  } catch (error) {
    console.error('❌ テスト失敗:', error instanceof Error ? error.message : String(error));
    
    if (error instanceof Error && error.message.includes('API認証情報')) {
      console.log('\n🔧 設定手順:');
      console.log('1. Google Cloud Console で API キーを取得');
      console.log('2. .env ファイルに GOOGLE_SHEETS_API_KEY を設定');
      console.log('3. または Service Account を使用する場合は認証情報を設定');
      console.log('4. npm run test:sheets でテスト実行');
    }
  }
}

// テスト実行
testSheetsAPI();