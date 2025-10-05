import dotenv from 'dotenv';
import SheetsClient from './lib/sheets.js';

// 環境変数を明示的に読み込み
dotenv.config({ path: '.env' });

async function testC2Cell(): Promise<void> {
  try {
    console.log('🔄 C2セル読み取りテスト開始...\n');
    
    const client = new SheetsClient();
    
    // C2セルの値を読み取り
    console.log('🎯 C2セルの値を取得中...');
    const c2Value = await client.readCell('C2');
    console.log('📋 C2セルの値:', c2Value);
    
    // 念のため周辺のセルも確認
    console.log('\n📖 C1:C5の範囲も確認...');
    const rangeC1C5 = await client.readRange('C1:C5');
    rangeC1C5.forEach((row, index) => {
      console.log(`  C${index + 1}:`, row[0] || '(空)');
    });
    
    console.log('\n✅ テスト完了！');
    
  } catch (error) {
    console.error('❌ テスト失敗:', error instanceof Error ? error.message : String(error));
    
    if (error instanceof Error && error.message.includes('API認証情報')) {
      console.log('\n🔧 設定が必要です:');
      console.log('1. .env ファイルに GOOGLE_SHEETS_API_KEY を設定してください');
    }
  }
}

// テスト実行
testC2Cell();