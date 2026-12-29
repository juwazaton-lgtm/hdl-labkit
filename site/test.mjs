// Only development and CI use Playwright. Serve exactly the Pages subpath.
import assert from 'node:assert/strict';
import { createServer } from 'node:http';
import { readFile, mkdir, readdir } from 'node:fs/promises';
import { extname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';

const root = fileURLToPath(new URL('../build/hdl-labkit/', import.meta.url));
const output = process.env.PREVIEW_DIR;
const types = {'.png':'image/png', '.svg':'image/svg+xml', '.css':'text/css', '.js':'text/javascript', '.html':'text/html'};
const prefix = '/hdl-labkit/';
const files = await readdir(root, {recursive:true, withFileTypes:true});
assert.equal(files.filter(f => f.isFile()).length, 24);
assert.ok(files.every(f => !f.isSymbolicLink()));
const server = createServer(async (req, res) => {
  const path = req.url.slice(prefix.length);
  if (req.url.startsWith(prefix) && /^(zh\/)?[\w.-]*$/.test(path)) {
    const name = path.endsWith('/') || !path ? path+'index.html' : path;
    try {
      const bytes = await readFile(join(root,name));
      res.writeHead(200, {'Content-Type':types[extname(name)] || 'application/xml'});
      return res.end(bytes);
    } catch {}
  }
  res.writeHead(404).end();
});
await new Promise(resolve => server.listen(0, '127.0.0.1', resolve));
const base = 'http://127.0.0.1:' + server.address().port + prefix;
const errors = [];
let browser;
try {
  browser = await chromium.launch({executablePath:process.env.CHROME || '/usr/bin/google-chrome'});
  const page = await browser.newPage();
  page.setDefaultTimeout(5000);
  page.on('pageerror', error => errors.push(error.message));
  page.on('response', r => {if (!r.ok()) errors.push(r.url());});
  await page.route('**/*', route => {
    if (route.request().url().startsWith(base)) return route.continue();
    errors.push(route.request().url());
    return route.abort();
  });
  if (output) await mkdir(output, {recursive:true});
  for (const lang of ['en','zh-CN']) {
    const url = base + (lang === 'en' ? '' : 'zh/');
    await page.goto(url);
    assert.equal(await page.locator('html').getAttribute('lang'), lang);
    assert.equal(await page.locator('h1').count(), 1);
    assert.equal(await page.locator('meta[property="og:url"]').getAttribute('content'),
                 url.replace(base,'https://juwazaton-lgtm.github.io/hdl-labkit/'));
    assert.equal(await page.locator('img:not([alt])').count(), 0);
    const broken = await page.evaluate(async () => {
      const bad = [];
      for (const a of document.querySelectorAll('a[href],img[src],link[rel=icon],script[src]')) {
        const url = new URL(a.href || a.src);
        if (url.origin !== location.origin) {
          if (url.protocol !== 'https:') bad.push(url.href);
        } else if (!(await fetch(url)).ok || (url.hash && !document.getElementById(url.hash.slice(1)))) {
          bad.push(url.href);
        }
      }
      for (const img of document.images) img.loading = "eager";
      await Promise.all([...document.images].filter(i => i.hasAttribute('src')).map(i => i.decode()));
      return bad;
    });
    assert.deepEqual(broken, []);
    for (const width of [320,390,768,980,1280,1440]) {
      await page.setViewportSize({width, height:width < 600 ? 844 : 960});
      for (const light of [false,true]) {
        const theme = page.locator('#theme');
        if (await theme.getAttribute('aria-pressed') !== String(light)) await theme.click();
        assert.equal(await page.locator('html').evaluate(el=>el.classList.contains('light')),light);
        assert.ok(await page.evaluate(()=>document.documentElement.scrollWidth<=innerWidth), lang+' '+width);
        if (output && [390,1440].includes(width))
          await page.screenshot({path:join(output,lang+'-'+width+(light?'-light':'-dark')+'.png')});
      }
    }
    if (output) {
      for (const id of ['labs','features']) {
        await page.locator('#'+id).screenshot({path:join(output,lang+'-'+id+'.png')});
      }
    }
    await page.setViewportSize({width:390,height:844});
    await page.click('#menu');
    await page.click('nav a[href="#labs"]');
    assert.equal(await page.locator('#menu').getAttribute('aria-expanded'),'false');
    for (const [filter,n] of [['seq',5],['comb',3],['all',8]]) {
      await page.click('[data-filter="'+filter+'"]');
      assert.equal(await page.locator('.lab:visible').count(),n);
    }
    for (const a of await page.locator('[data-lab]').all()) {
      await a.click();
      await page.waitForSelector('dialog[open]');
      await page.locator('#wave').evaluate(i=>i.decode());
      assert.equal(await page.locator('#wave').getAttribute('src'), await a.evaluate(el=>el.href));
      const slug = await a.getAttribute('data-lab');
      assert.ok((await page.locator('#tutorial').getAttribute('href')).endsWith('/'+slug+'/README.md'));
      await page.keyboard.press('Escape');
      assert.ok(await a.evaluate(el=>document.activeElement===el));
    }
    await page.click('[data-os=linux]');
    assert.ok(await page.locator('#linux').isVisible());
    await page.click('[data-os=win]');
    assert.ok(await page.locator('#win').isVisible());
    await page.click('#lang');
    await page.waitForURL((lang==='en'?base+'zh/':base)+'index.html#labs');
    assert.equal(await page.locator('#theme').getAttribute('aria-pressed'),'true');
    console.log(lang, 'subpath, navigation, images, filters, dialogs, OS, 6 widths × 2 themes OK');
  }
  assert.deepEqual(errors,[]);
} finally {
  await browser?.close();
  server.close();
}
