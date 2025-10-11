import { GoogleGenerativeAI } from '@google/generative-ai';
import * as dotenv from 'dotenv';

dotenv.config({ path: '.env' });

async function listAvailableModels() {
  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) {
    throw new Error('GEMINI_API_KEY not found in environment variables');
  }

  const genAI = new GoogleGenerativeAI(apiKey);
  
  try {
    console.log('🔍 利用可能なモデルを確認中...');
    
    const models = await genAI.listModels();
    
    console.log('\n📋 利用可能なモデル一覧:');
    models.forEach((model, index) => {
      console.log(`${index + 1}. ${model.name}`);
      if (model.description) {
        console.log(`   説明: ${model.description}`);
      }
      if (model.supportedGenerationMethods) {
        console.log(`   サポート機能: ${model.supportedGenerationMethods.join(', ')}`);
      }
      console.log('');
    });
    
    // TTSモデルを探す
    const ttsModels = models.filter(model => 
      model.name.includes('tts') || 
      model.name.includes('speech') ||
      model.description?.toLowerCase().includes('speech')
    );
    
    if (ttsModels.length > 0) {
      console.log('🎵 TTS関連モデル:');
      ttsModels.forEach(model => {
        console.log(`- ${model.name}`);
      });
    } else {
      console.log('⚠️  TTS関連モデルが見つかりませんでした');
    }
    
  } catch (error) {
    console.error('❌ エラー:', error);
  }
}

listAvailableModels().catch(console.error);