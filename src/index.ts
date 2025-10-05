import SheetsClient from './lib/sheets.js';

console.log('🚀 Auto Video Generator starting...');

async function main() {
  try {
    const client = new SheetsClient();
    const info = await client.getSpreadsheetInfo();
    console.log('📊 Connected to spreadsheet:', info.title);
    
    // メインの処理をここに追加
    
  } catch (error) {
    console.error('❌ Error:', error);
  }
}

main();