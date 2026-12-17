// Real UI captures for the later human-narrated video. No confirmation is clicked.
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const fs=require('node:fs');const path=require('node:path');
(async()=>{
 const root=path.resolve(__dirname,'..'),out=path.join(root,'deliverables','screens');
 fs.mkdirSync(out,{recursive:true});
 const browser=await chromium.launch({channel:'msedge',headless:true});
 try{
  const page=await browser.newPage({viewport:{width:1440,height:1100}});
  await page.goto(process.env.CHEF_DEMO_URL || 'http://127.0.0.1:8502',{waitUntil:'domcontentloaded'});
  await page.getByText('Less waste. Better meals.',{exact:true}).waitFor();
  await page.getByRole('textbox',{name:'Your request',exact:true}).waitFor();
  await page.getByRole('button',{name:'Start a new session',exact:true}).waitFor();
  if(process.argv.includes('--layout-only')){
   await page.screenshot({path:path.join(out,'adaptive_home.png'),fullPage:true});
   console.log('Captured real UI: adaptive_home.png');return;
  }
  await page.getByRole('combobox').first().click();
  await page.getByRole('option',{name:'3 · Adaptive planner',exact:true}).click();
  for(const [name,criterion] of [['adaptive_expiry.png','Prioritize expiry.'],['adaptive_missing.png','Choose the fewest missing ingredient lines.']]){
   await page.getByRole('textbox',{name:'Your request',exact:true}).fill('Compare spinach omelette and spinach rice for 2 servings. '+criterion+' Do not order.');
   await page.getByRole('button',{name:'Ask the chef',exact:true}).click();
   await page.getByText(/^Level 3 ·/).first().waitFor({timeout:240000});
   // Wait for this specific request to appear in the result history.
   await page.getByText('Compare spinach omelette and spinach rice for 2 servings. '+criterion+' Do not order.',{exact:true}).waitFor({timeout:240000});
   const plan=page.getByText('Execution plan',{exact:true}).first();
   if(await plan.count())await plan.click();
   await page.screenshot({path:path.join(out,name),fullPage:true});
   console.log('Captured real UI: '+name);
  }
 }finally{await browser.close();}
})().catch(error=>{console.error(error);process.exitCode=1;});
