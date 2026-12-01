const { chromium } = require('@playwright/test');
const path = require('node:path');
const assert = require('node:assert/strict');
(async()=>{
const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
const page=await browser.newPage({viewport:{width:1366,height:768}});
const months=Array.from({length:1},(_,i)=>{const d=new Date(Date.UTC(2026,10-i,1));return {month:d.toISOString().slice(0,7),transaction_count:1,income:'2000.00',expense:'120.00',balance:'1880.00'}});
await page.addInitScript(()=>sessionStorage.setItem('blockledger_access_token','visual-fixture'));
await page.route('**/api/**',async route=>{const u=new URL(route.request().url());let data=[];if(u.pathname.endsWith('/months'))data=months;else if(u.pathname.endsWith('/auth/me'))data={id:1,username:'Steve'};else if(u.pathname.endsWith('/transactions'))data=[{id:1,kind:'expense',amount:'120.00',note:'视觉测试账目',occurred_at:'2026-11-05T04:00:00Z'}];await route.fulfill({json:data});});
await page.goto('http://127.0.0.1:5173/history');await page.locator('.history-book').first().waitFor();await page.waitForTimeout(900);
const out=path.resolve(__dirname, '../../docs/visual-evidence');
for(const [w,h] of [[1366,768],[1672,941]]){await page.setViewportSize({width:w,height:h});await page.waitForTimeout(400);await page.screenshot({path:path.join(out,`bookshelf-blank-books-${w}.png`)}); console.log(w,await page.locator('.history-scroll').evaluate(e=>({height:e.clientHeight,scrollHeight:e.scrollHeight,books:e.querySelectorAll('button').length})));}
await page.locator('.history-book').first().click();await page.getByRole('dialog').waitFor();assert.match(await page.getByRole('dialog').innerText(), /视觉测试账目/);console.log('month dialog',await page.getByRole('dialog').innerText());await page.getByRole('button',{name:'关闭',exact:true}).click();await page.waitForTimeout(700);assert.equal(await page.locator('.history-slot--empty').count(),26);assert.equal(await page.locator('.history-book--placeholder').count(),26);assert.equal((await page.locator('.history-book--placeholder').allTextContents()).join('').trim(),'');console.log('PASS: 26 blank decorative books, one real month, and month dialog');
await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});


