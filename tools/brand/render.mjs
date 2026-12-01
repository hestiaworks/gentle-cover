// Render tools/brand/icon.svg and the logo into custom_components/gentle_cover/brand.
// Run with a Playwright install:
//   FONTS=<dir with barlow-500/700.woff2> PLAYWRIGHT=<path to playwright/index.mjs> node tools/brand/render.mjs
const { webkit } = await import(process.env.PLAYWRIGHT ?? 'playwright');
import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const OUT = path.join(ROOT, 'custom_components/gentle_cover/brand');
const FONTS = process.env.FONTS ?? path.join(ROOT, 'custom_components/gentle_cover/frontend/fonts');
const SVG = fs.readFileSync(path.join(ROOT, 'tools/brand/icon.svg'), 'utf8');
const icon = (bg) => SVG.replaceAll('#0E1012', bg);
const glyph = SVG.slice(SVG.indexOf('<g '), SVG.indexOf('</g>') + 4);
const face = (w) => "@font-face{font-family:Barlow;font-weight:" + w + ";src:url(data:font/woff2;base64," + fs.readFileSync(FONTS + "/barlow-" + w + ".woff2").toString("base64") + ") format('woff2')}";
const logo = (bg, ink) => '<div style="width:440px;height:128px;display:flex;align-items:center;gap:20px;padding-left:40px;box-sizing:border-box;background:' + bg + ';border-top-left-radius:28px">'
  + '<svg viewBox="0 0 256 256" width="72" height="72">' + glyph + '</svg>'
  + '<div style="font-family:Barlow;line-height:1.05"><div style="font-weight:700;font-size:36px;color:' + ink + '">Gentle</div><div style="font-weight:500;font-size:34px;color:#F36D21">Cover</div></div></div>';
const page = (body) => '<style>' + face(500) + face(700) + 'body{margin:0;background:transparent}</style>' + body;
const shoot = async (pg, html, sel, file) => {
  await pg.setContent(page(html));
  await pg.evaluate(() => document.fonts.ready);
  await pg.locator(sel).screenshot({ path: file, omitBackground: true });
};
const b = await webkit.launch();
for (const [suffix, scale] of [['', 1], ['@2x', 2]]) {
  const ctx = await b.newContext({ deviceScaleFactor: scale, viewport: { width: 440, height: 256 } });
  const pg = await ctx.newPage();
  for (const [pre, bg, ink] of [['', '#0E1012', '#F2F5F7'], ['dark_', '#171B1F', '#F2F5F7']]) {
    await shoot(pg, '<div id=i style="width:256px;height:256px">' + icon(bg) + '</div>', '#i', path.join(OUT, pre + 'icon' + suffix + '.png'));
    await shoot(pg, '<div id=l>' + logo(bg, ink) + '</div>', '#l > div', path.join(OUT, pre + 'logo' + suffix + '.png'));
  }
  await ctx.close();
}
await b.close();
