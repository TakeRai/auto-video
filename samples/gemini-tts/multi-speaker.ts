import { GoogleGenerativeAI } from '@google/generative-ai';
import * as fs from 'fs';
import * as path from 'path';
import * as dotenv from 'dotenv';

dotenv.config({ path: '.env' });

async function multiSpeakerTTS() {
  const apiKey = process.env.GEMINI_API_KEY;
  if (!apiKey) {
    throw new Error('GEMINI_API_KEY not found in environment variables');
  }

  const genAI = new GoogleGenerativeAI(apiKey);
  
  // Flash TTS モデルを使用（記事で確認した正しいモデル名）
  const model = genAI.getGenerativeModel({ 
    model: 'gemini-2.5-flash-preview-tts'
  });

  // 美容対談スクリプト（約1000文字）
  const conversationScript = `
Speaker1: [bright] こんにちは！美容ライターの田中です。今日は話題の韓国スキンケアについて詳しくお話しします。

Speaker2: [upbeat] よろしくお願いします！美容アドバイザーの山田です。最近、日本でも韓国コスメが大人気ですよね。

Speaker1: [informative] そうですね。特に「ガラス肌」という言葉で表現される、つやつやで透明感のある肌への憧れが強まっています。韓国では10ステップスキンケアが基本なんです。

Speaker2: [curious] 10ステップですか！具体的にはどのような手順なのでしょうか？

Speaker1: [gentle] まず、オイルクレンジング、ウォータークレンジングでダブル洗顔。次にトナー、エッセンス、セラム、アンプル、アイクリーム、モイスチャライザー、そして日中はサンスクリーンです。

Speaker2: [amazed] すごく丁寧なケアですね！でも毎日続けるのは大変そう...。初心者にはどのステップから始めるのがおすすめですか？

Speaker1: [encouraging] 無理をせず、まずは基本の3ステップから始めましょう。洗顔、化粧水、保湿クリームです。慣れてきたら美容液やアイクリームを追加していけばいいんです。

Speaker2: [interested] なるほど！韓国コスメの中でも、特に注目すべき成分はありますか？

Speaker1: [enthusiastic] はい！ナイアシンアミド、レチノール、ビタミンC、そしてカタツムリエキスやプロポリスなどの自然由来成分も人気です。これらは美白効果や抗老化作用が期待できます。

Speaker2: [thoughtful] 日本人の肌にも合うのでしょうか？

Speaker1: [reassuring] もちろんです！ただし、新しい製品を使う時は必ずパッチテストを行って、肌に合うかどうか確認することが大切ですね。美しい肌は一日にしてならず、継続が鍵です！
  `;

  try {
    console.log('🎭 マルチスピーカー音声生成開始...');
    console.log('📝 会話の長さ:', conversationScript.length, '文字');
    
    const result = await model.generateContent({
      contents: [{
        role: 'user',
        parts: [{ text: conversationScript }]
      }],
      generationConfig: {
        responseModalities: ['AUDIO'],
        speechConfig: {
          voiceConfig: {
            prebuiltVoiceConfig: {
              voiceName: 'Kore'
            }
          }
        }
      }
    } );

    // 音声データを保存
    const audioData = result.response.candidates?.[0]?.content?.parts?.[0];
    if (audioData && 'inlineData' in audioData && audioData.inlineData?.data) {
      const outputPath = path.join(__dirname, 'output', 'beauty-conversation.wav');
      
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
      
      console.log('✅ 美容対談音声ファイルを保存しました:', outputPath);
      console.log('📊 ファイルサイズ:', (audioBuffer.length / 1024).toFixed(2), 'KB');
      console.log('⏱️  推定再生時間:', Math.round(conversationScript.length / 200), '分'); // 1分間約200文字の想定
    } else {
      console.error('❌ 音声データの取得に失敗しました');
      console.log('レスポンス構造:', JSON.stringify(result.response, null, 2));
    }
    
  } catch (error) {
    console.error('❌ エラー:', error);
  }
}

// 実行
multiSpeakerTTS().catch(console.error);