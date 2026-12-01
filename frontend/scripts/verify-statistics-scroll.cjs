const {chromium}=require('@playwright/test');const path=require('node:path');const assert=require('node:assert/strict');
(async()=>{const b=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true});const p=await b.newPage({viewport:{width:1366,height:768}});
await p.addInitScript(()=>sessionStorage.setItem('blockledger_access_token','visual-fixture'));
await p.route('**/api/**',async r=>{let u=new URL(r.request().url());let data=[];if(u.pathname.endsWith('/auth/me'))data={id:1,username:'Steve'};if(u.pathname.includes('statistics')){const period=u.searchParams.get('period')||'2026';data={period,scope:period.length===4?'year':'month',currency:'CNY',totals:{income:'12500.00',expense:'8730.00',balance:'3770.00'},buckets:Array.from({length:6},(_,i)=>({key:`2026-${String(i+6).padStart(2,'0')}`,income:String(1800+i*140),expense:String(1400+i*22),balance:String(400+i*118)})),categories:['住宿','餐饮','学习','购物','交通','娱乐','医疗','通讯','日用','旅行','运动','其他'].map((name,i)=>({name,kind:'expense',amount:String((12-i)*87.3)}))};}await r.fulfill({json:data});});
await p.goto('http://127.0.0.1:5173/statistics');await p.locator('.statistics-legend li').first().waitFor();await p.waitForTimeout(900);
for(const [width,height] of [[1366,768],[1671,941]]) {
 await p.setViewportSize({width,height});await p.waitForTimeout(400);
 const list=p.locator('.statistics-legend');
 await list.evaluate(e=>e.scrollTop=0);
 assert.ok(await list.evaluate(e=>e.firstElementChild.getBoundingClientRect().top>=e.getBoundingClientRect().top),'first category reachable');
 assert.equal(await list.locator('li').first().locator('.statistics-legend__name').innerText(),'住宿');
 await list.evaluate(e=>e.scrollTop=e.scrollHeight);
 assert.ok(await list.evaluate(e=>e.lastElementChild.getBoundingClientRect().bottom<=e.getBoundingClientRect().bottom+1),'last category reachable');
 await list.evaluate(e=>e.scrollTop=0);
 await p.screenshot({path:path.resolve(__dirname,`../../docs/visual-evidence/statistics-scroll-${width}.png`)});
}
await p.getByRole('tab',{name:'月度',exact:true}).click();await p.getByRole('heading',{name:'每日收支对比'}).waitFor();assert.equal(await p.getByRole('tab',{name:'月度',exact:true}).getAttribute('aria-selected'),'true');await p.getByRole('button',{name:'上个月'}).click();console.log('PASS: first and last of 12 categories reachable at both viewports; period controls work');await b.close();})().catch(e=>{console.error(e);process.exit(1)});
