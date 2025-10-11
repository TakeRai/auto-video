import { GoogleGenerativeAI } from '@google/generative-ai';
import * as fs from 'fs';
import * as path from 'path';
import * as dotenv from 'dotenv';

dotenv.config({ path: '.env' });

async function singleSpeakerTTS() {
  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) {
    throw new Error('GEMINI_API_KEY not found in environment variables');
  }

  const genAI = new GoogleGenerativeAI(apiKey);
  
  // Flash TTS モデルを使用（記事で確認した正しいモデル名）
  const model = genAI.getGenerativeModel({ 
    model: 'gemini-2.5-flash-preview-tts'
  });

  const text = `
こんにちは！今日は最新のスキンケアトレンドについてお話しします。
[upbeat] 特に注目したいのは、ビタミンC誘導体を使った美容液です。
[informative] この成分は肌の透明感を高め、シミやくすみの改善に効果があります。
[gentle] 毎日のお手入れに取り入れて、美しい肌を目指しましょう。
  `;

  try {
    console.log('🎵 シングルスピーカー音声生成開始...');
    console.log('テキスト:', text.trim());
    
    const result = await model.generateContent({
      contents: [{
        role: 'user', 
        parts: [{ text }]
      }],
      generationConfig: {
        responseModalities: ['AUDIO']
      },
      speechConfig: {
        voiceConfig: {
          prebuiltVoiceConfig: {
            voiceName: 'Kore'
          }
        }
      }
    } );

    // 音声データを保存
    const audioData = result.response.candidates?.[0]?.content?.parts?.[0];
    if (audioData && 'inlineData' in audioData && audioData.inlineData?.data) {
      const outputPath = path.join(__dirname, 'output', 'single-speaker.wav');
      
      // outputディレクトリを作成
      const outputDir = path.dirname(outputPath);
      if (!fs.existsSync(outputDir)) {
        fs.mkdirSync(outputDir, { recursive: true });
      }
      
      const data = audioData.inlineData.data;
      
      if (!data) {
        console.error('❌ Base64データが見つかりません');
        return;
      }
      
      // Base64データをデコードして保存
      const audioBuffer = Buffer.from(data, 'base64');
      fs.writeFileSync(outputPath, audioBuffer);
      
      console.log('✅ 音声ファイルを保存しました:', outputPath);
      console.log('📊 ファイルサイズ:', (audioBuffer.length / 1024).toFixed(2), 'KB');
    } else {
      console.error('❌ 音声データの取得に失敗しました');
      console.log('レスポンス構造:', JSON.stringify(result.response, null, 2));
    }
    
  } catch (error) {
    console.error('❌ エラー:', error);
  }
}

// 実行
singleSpeakerTTS().catch(console.error);