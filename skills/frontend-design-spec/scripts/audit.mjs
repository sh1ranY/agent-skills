// 从待检项目运行，避免依赖 Skill 所在目录的模块。
import { createRequire } from 'node:module';
import path from 'node:path';
import fs from 'node:fs';

const [url, ...args] = process.argv.slice(2);
const widths = args.flatMap(s => s.split(',')).map(Number);
if (!/^https?:\/\//.test(url) || !widths.length || widths.some(w => !Number.isInteger(w) || w < 1)) {
  console.error('用法：node audit.mjs <http(s)网址> <宽度1> [宽度2 ...]');
  process.exit(2);
}
const targetURL=new URL(url);
if (targetURL.username || targetURL.password) throw Error('Use a public or local preview without embedded credentials.');
let chromium;
try {
  ({ chromium } = createRequire(path.resolve('package.json'))('playwright-core'));
} catch {
  console.error('当前项目未找到 playwright-core。请在待检项目根目录运行，缺少时可用 npm install -D playwright-core，并准备 Chrome。');
  process.exit(2);
}

function measure() {
  const cv = document.createElement('canvas');
  cv.width = cv.height = 1;
  const ctx = cv.getContext('2d', { willReadFrequently: true });
  function rgba(value) {
    ctx.clearRect(0, 0, 1, 1);
    ctx.fillStyle = value;
    ctx.fillRect(0, 0, 1, 1);
    const [r, g, b, a] = ctx.getImageData(0, 0, 1, 1).data;
    return [r, g, b, a / 255];
  }
  const over = (a, b) => b.map((c, i) => a[i] * a[3] + c * (1 - a[3]));
  const lum = rgb => rgb.reduce((sum, c, i) => {
    const x = c / 255;
    return sum + [0.2126, 0.7152, 0.0722][i] * (x <= 0.04045 ? x / 12.92 : ((x + 0.055) / 1.055) ** 2.4);
  }, 0);
  const fonts = new Set(), spacing = new Set();
  const low = [], small = [], cut = [], manual = [];
  const target = matchMedia('(pointer: coarse)').matches ? 44 : 28;
  let minRatio = Infinity, texts = 0, controls = 0;
  for (const el of document.querySelectorAll('body *')) {
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (!r.width || !r.height || cs.visibility !== 'visible' || el.closest('svg, [hidden]')) continue;
    if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    const name = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '.' + [...el.classList].join('.'));
    for (const k of ['paddingTop','paddingBottom','paddingLeft','paddingRight','marginTop','marginBottom','marginLeft','marginRight','rowGap','columnGap']) {
      if (parseFloat(cs[k])) spacing.add(cs[k]);
    }
    if (el.matches('button,a[href],input,textarea,select,summary,[role=button],[role=radio],[role=checkbox],[role=switch]')) {
      controls++;
      if (r.width < target - 0.5 || r.height < target - 0.5) small.push({ name, width: r.width, height: r.height });
    }
    const own = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if ((own || el.innerText?.trim()) && el.clientWidth &&
        (['hidden','clip'].includes(cs.overflowX) && el.scrollWidth > el.clientWidth + 1 ||
         ['hidden','clip'].includes(cs.overflowY) && el.scrollHeight > el.clientHeight + 1)) {
      cut.push({ name, ellipsis: cs.textOverflow === 'ellipsis', clamp: cs.webkitLineClamp });
    }
    if (!own) continue;
    fonts.add(cs.fontSize);
    texts++;
    const layers = [];
    for (let p = el; p; p = p.parentElement) {
      const style = getComputedStyle(p);
      layers.unshift(style);
      if (style.backgroundImage !== 'none') manual.push(name);
    }
    let fg = rgba(cs.color), bg = [0,0,0,0];
    // 祖先透明度作用于合成后的整层。
    function blend(a, b, opacity) {
      const alpha = a[3] + (1 - a[3]) * b[3];
      const rgb = [0,1,2].map(i => alpha ? (a[i]*a[3] + b[i]*b[3]*(1-a[3]))/alpha : 0);
      return [...rgb, alpha * opacity];
    }
    for (const style of layers.reverse()) {
      const base = rgba(style.backgroundColor);
      fg = blend(fg, base, +style.opacity);
      bg = blend(bg, base, +style.opacity);
    }
    const white = [255,255,255], a = lum(over(fg, white)), b = lum(over(bg, white));
    const ratio = (Math.max(a,b) + 0.05) / (Math.min(a,b) + 0.05);
    const px = parseFloat(cs.fontSize);
    const need = px >= 24 || (px >= 18.67 && +cs.fontWeight >= 700) ? 3 : 4.5;
    minRatio = Math.min(minRatio, ratio);
    if (ratio < need) low.push({ name, ratio: +ratio.toFixed(2), need });
  }
  const stats = set => ({ count: set.size, values: [...set].sort((a,b) => parseFloat(a)-parseFloat(b)) });
  return { texts, minRatio: texts ? +minRatio.toFixed(2) : null, low, controls, target, small,
    fonts: stats(fonts), spacing: stats(spacing), overflowX: Math.max(0, document.documentElement.scrollWidth-innerWidth),
    cut, manualBackgrounds: [...new Set(manual)] };
}

const out = fs.mkdtempSync(path.resolve('.ui-audit-'));
console.error('Local evidence:',out);
fs.mkdirSync(out, { recursive: true });
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : { channel: 'chrome' });
try {
  const results = {};
  for (const width of widths) {
    const page = await browser.newPage({ viewport: { width, height: 900 }, hasTouch: width < 600, reducedMotion: 'reduce' });
    const response = await page.goto(url, { waitUntil: 'load' });
    if (!response?.ok()) throw Error('页面加载失败 ' + response?.status());
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(out, width + '.png'), fullPage: true, animations: 'disabled' });
    results[width] = await page.evaluate(measure);
    await page.close();
  }
  const report = JSON.stringify(results, null, 2);
  fs.writeFileSync(path.join(out, 'report.json'), report);
  console.log(report);
} finally {
  await browser.close();
}
