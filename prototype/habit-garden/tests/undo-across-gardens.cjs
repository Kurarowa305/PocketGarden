const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const assert=require('node:assert/strict');
const path=require('node:path');
const {pathToFileURL}=require('node:url');

(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH});
  try {
    const page=await browser.newPage({viewport:{width:390,height:1600}});
    await page.goto(pathToFileURL(path.resolve(__dirname,'../web/index.html')).href);
    await page.evaluate(()=>{
      const logs=Array.from({length:6},(_,i)=>({id:1,day:'2025-01-0'+(i+1)}));
      localStorage.setItem(prefix+'personal',JSON.stringify({habits:[{id:1,name:'A'},{id:2,name:'B'}],logs,savedGardens:0}));
    });
    await page.reload();
    const click=selector=>page.locator(selector).click();
    const undo=async id=>{await click('[data-undo-menu="'+id+'"]');await click('[data-undo]');};
    await click('[data-log="1"]');
    await click('[data-save-garden]');
    assert(await page.locator('#sheet').isVisible());
    await click('#close');
    await click('[data-save-garden]');
    const completionShares=await page.locator('#sheet [data-share]').count();
    await click('#nextGarden');
    await click('[data-log="2"]');
    await page.locator('.growth').waitFor({state:'hidden'});
    await undo(1);
    assert.equal(await page.locator('.step-label').innerText(),'0/7steps');
    await page.reload();
    assert.equal(await page.locator('.step-label').innerText(),'0/7steps');
    assert.equal(await page.locator('[data-log="2"]').getAttribute('aria-pressed'),'true');
    assert.equal(await page.locator('[data-log="1"]').getAttribute('aria-pressed'),'false');
    await undo(2);
    assert.equal(await page.locator('.step-label').innerText(),'0/7steps');
    await click('[data-log="1"]');
    assert.equal(await page.locator('.step-label').innerText(),'1/7steps');
    await click('[data-tab="library"]');
    await click('.album');
    assert.match(await page.locator('.summary').innerText(),/7 回/);
    assert.equal(await page.locator('[data-share]').count(),1);
    assert.equal(completionShares,0);
  } finally {await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
