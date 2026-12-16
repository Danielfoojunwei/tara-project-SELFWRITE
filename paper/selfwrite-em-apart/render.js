// Render paper.html to PDF with the same page settings as the reference report.
// Usage: node render.js <out.pdf>   (run from this directory)
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const out = process.argv[2] || 'paper.pdf';
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.join(__dirname, 'paper.html')); await p.waitForLoadState('networkidle');
  await p.pdf({ path: out, format: 'A4', printBackground: true, displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="font-size:8px;color:#666;width:100%;text-align:center;font-family:Inter,sans-serif"><span class="pageNumber"></span></div>',
    margin: { top: '17mm', bottom: '18mm', left: '17mm', right: '17mm' } });
  await b.close();
})();
