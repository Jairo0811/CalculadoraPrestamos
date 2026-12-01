// Renderiza el tráiler: captura cada fotograma de src/trailer.html y lo codifica con FFmpeg.
// Uso:
//   node scripts/render.cjs frames 0.6 2.4 5.7     → JPG de prueba en build/frames/
//   node scripts/render.cjs video                   → build/scenes/*.mp4 (una por escena)
const path = require('node:path');
const fs = require('node:fs');
const { spawn } = require('node:child_process');
const { chromium } = require(path.resolve(__dirname, '../../calculadora-prestamos/node_modules/playwright'));

const ROOT = path.resolve(__dirname, '..');
const FPS = 30;
const SCENES = [[0, 2], [2, 4], [4, 6], [6, 8], [8, 10]]; // segundos, una escena por compás musical

async function open() {
  const browser = await chromium.launch({ args: ['--font-render-hinting=none'] });
  const page = await (await browser.newContext({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 })).newPage();
  await page.goto('file://' + path.join(ROOT, 'src/trailer.html'));
  await page.waitForFunction(() => window.ready === true);
  await page.evaluate(() => document.fonts.ready);
  return { browser, page };
}

async function frame(page, t) {
  await page.evaluate(tt => window.renderAt(tt), t);
  return page.screenshot({ type: 'jpeg', quality: 92 });
}

function encode(file, frames) {
  return new Promise((resolve, reject) => {
    const tmp = file.replace(/\.mp4$/, '.part.mp4');
    const ff = spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS), '-movflags', '+faststart', tmp]);
    ff.on('close', code => code === 0 ? (fs.renameSync(tmp, file), resolve()) : reject(new Error('ffmpeg ' + code)));
    frames(ff.stdin).then(() => ff.stdin.end(), reject);
  });
}

(async () => {
  const [mode, ...rest] = process.argv.slice(2);
  const { browser, page } = await open();
  if (mode === 'frames') {
    fs.mkdirSync(path.join(ROOT, 'build/frames'), { recursive: true });
    for (const t of rest.map(Number)) fs.writeFileSync(path.join(ROOT, `build/frames/t${t.toFixed(2)}.jpg`), await frame(page, t));
  } else {
    fs.mkdirSync(path.join(ROOT, 'build/scenes'), { recursive: true });
    const only = rest.map(Number);
    for (const [i, [a, b]] of SCENES.entries()) {
      if (only.length && !only.includes(i + 1)) continue;
      const started = Date.now();
      await encode(path.join(ROOT, `build/scenes/scene${i + 1}.mp4`), async stdin => {
        for (let f = Math.round(a * FPS); f < Math.round(b * FPS); f++) {
          const buf = await frame(page, f / FPS);
          if (!stdin.write(buf)) await new Promise(r => stdin.once('drain', r));
        }
      });
      console.log(`escena ${i + 1}: ${((Date.now() - started) / 1000).toFixed(1)} s`);
    }
  }
  await browser.close();
})();
