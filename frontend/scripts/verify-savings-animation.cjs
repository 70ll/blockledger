const {chromium}=require('@playwright/test');
const assert=require('node:assert/strict');
const path=require('node:path');
(async()=>{
 const browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});
 const page=await browser.newPage({viewport:{width:1366,height:768}});
 let balance='1000.00',fail=false;
 const summary=()=>({balance,goal:{name:'新键盘',target_amount:'5000.00'},entries:[]});
 await page.addInitScript(()=>sessionStorage.setItem('blockledger_access_token','visual-fixture'));
 await page.route('**/api/**',async r=>{const u=new URL(r.request().url());
 if(u.pathname.includes('/savings')&&r.request().method()==='POST'){
 if(fail)return r.fulfill({status:400,json:{detail:'测试存入失败'}});
 balance= r.request().postDataJSON().amount==='1.00'?'3451.00':'3450.00';return r.fulfill({json:summary()});
 }
 await r.fulfill({json:u.pathname.endsWith('/savings')?summary():u.pathname.endsWith('/auth/me')?{id:1,username:'Steve'}:[]});});
 await page.goto('http://127.0.0.1:5173/savings');await page.locator('.savings-jar__emerald').first().waitFor();
 const deposit=async amount=>{await page.locator('.savings-action--deposit').click();await page.getByPlaceholder('100.00').fill(amount);await page.getByRole('button',{name:'确认存入',exact:true}).click();};
 await deposit('2450');await page.waitForTimeout(180);
 const moving=await page.locator('.savings-jar__emerald').evaluateAll(es=>es.some(e=>Math.abs(new DOMMatrix(getComputedStyle(e).transform).m42)>1));assert.ok(moving,'deposit animates');
 await page.screenshot({path:path.resolve(__dirname,'../../docs/visual-evidence/savings-deposit-motion.png')});
 await page.waitForTimeout(1800);assert.equal(await page.locator('.savings-jar__emerald').count(),10);
 await page.screenshot({path:path.resolve(__dirname,'../../docs/visual-evidence/savings-deposit-settled.png')});
 await deposit('1');await page.waitForTimeout(180);assert.ok(await page.locator('.savings-jar__emerald').evaluateAll(es=>es.some(e=>Math.abs(new DOMMatrix(getComputedStyle(e).transform).m42)>1)),'small deposit animates');await page.waitForTimeout(900);
 fail=true;await deposit('100');await page.getByRole('alert').waitFor();assert.equal(await page.locator('.savings-jar__emerald').count(),10);await page.getByRole('button',{name:'取消',exact:true}).click();
 await page.reload();await page.locator('.savings-jar__emerald').first().waitFor();assert.equal(await page.locator('.savings-jar__emerald').count(),10);
 await page.emulateMedia({reducedMotion:'reduce'});await page.reload();await page.locator('.savings-jar__emerald').first().waitFor();fail=false;await deposit('1');await page.waitForTimeout(100);assert.ok(await page.locator('.savings-jar__emerald').evaluateAll(es=>es.every(e=>Math.abs(new DOMMatrix(getComputedStyle(e).transform).m42)<1)));
 console.log('PASS: deposit fall, same-density feedback, failure keeps pile, refresh restores pile, reduced-motion static');await browser.close();
})().catch(e=>{console.error(e);process.exit(1)});
