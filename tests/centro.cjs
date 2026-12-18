// Revisión manual reproducible con Playwright y Chrome locales.
const {chromium}=require("playwright");
const {pathToFileURL}=require("node:url");
const assert=require("node:assert/strict");
(async()=>{
 const [file,out]=process.argv.slice(2);
 const b=await chromium.launch({channel:"chrome",headless:true});
 try{
  const p=await b.newPage({viewport:{width:1400,height:940}});
  const errors=[];
  p.on("pageerror",e=>errors.push(e.message));
  p.on("request",r=>{if(!r.url().startsWith("file:"))errors.push("external")});
  p.setDefaultTimeout(3500);
  await p.goto(pathToFileURL(file).href);
  await p.locator("#corte").selectOption("0");
  await p.screenshot({path:out,fullPage:true});
  for(const w of [1400,720,375,320]){
   await p.setViewportSize({width:w,height:850});
   for(const k of await p.locator("nav button").all()){
    await k.click();
    assert(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth));
    await p.locator("td button").first().click();
    assert(await p.locator("dialog").isVisible());
    await p.keyboard.press("Escape");
   }
  }
  await p.getByRole("button",{name:"Controles",exact:true}).click();
  await p.fill("#buscar","CT-27");
  assert.equal(await p.locator("tbody tr").count(),1);
  const missing=await p.locator("#corte option").filter({hasText:"Sin señal"}).first().getAttribute("value");
  await p.locator("#corte").selectOption(missing);
  assert(await p.locator("#aviso").isVisible());
  assert.deepEqual(errors,[]);
  console.log("9 vistas, 4 anchos, búsqueda, cambio de corte y detalles correctos");
 } finally {await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
