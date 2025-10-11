import * as textToSpeech from '@google-cloud/text-to-speech';
import * as fs from 'fs';
import * as path from 'path';
import * as dotenv from 'dotenv';

dotenv.config({ path: '.env' });

async function cloudTTSSingle() {
  try {
    // Google Cloud認証情報をAPIキーで設定
    const client = new textToSpeech.TextToSpeechClient({
      apiKey: process.env.GEMINI_API_KEY
    });

    const text = `
こんにちは！今日は最新のスキンケアトレンドについてお話しします。
特に注目したいのは、ビタミンC誘導体を使った美容液です。
この成分は肌の透明感を高め、シミやくすみの改善に効果があります。
毎日のお手入れに取り入れて、美しい肌を目指しましょう。
    `;

    console.log('🎵 Google Cloud TTS シングルスピーカー音声生成開始...');
    console.log('テキスト:', text.trim());

    // Gemini TTSリクエスト設定
    const request = {
      input: { text: text.trim() },
      voice: {
        model: 'gemini-2.5-flash-tts',
        languageCode: 'ja-JP',
        name: 'ja-JP-Standard-A'
      },
      audioConfig: {
        audioEncoding: 'MP3' as const,
      },
    };

    console.log('📞 TTS API呼び出し中...');
    
    // 音声合成実行
    const [response] = await client.synthesizeSpeech(request);

    // 音声データを保存
    if (response.audioContent) {
      const outputPath = path.join(__dirname, 'output', 'cloud-tts-single.mp3');
      
      // outputディレクトリを作成
      const outputDir = path.dirname(outputPath);
      if (!fs.existsSync(outputDir)) {
        fs.mkdirSync(outputDir, { recursive: true });
      }
      
      // 音声ファイルを保存
      fs.writeFileSync(outputPath, response.audioContent, 'binary');
      
      console.log('✅ 音声ファイルを保存しました:', outputPath);
      console.log('📊 ファイルサイズ:', (response.audioContent.length / 1024).toFixed(2), 'KB');
    } else {
      console.error('❌ 音声データの取得に失敗しました');
    }
    
  } catch (error) {
    console.error('❌ エラー:', error);
  }
}

// 実行
cloudTTSSingle().catch(console.error);