const {chromium}=require("playwright");
const assert=require("node:assert/strict");
const path=require("node:path");
const [port,out]=process.argv.slice(2);
const origin="http://127.0.0.1:"+port;
(async()=>{
  const b=await chromium.launch({channel:"chrome",headless:true});
  try{
    const p=await b.newPage({viewport:{width:1440,height:900}});
    const errors=[];
    p.setDefaultTimeout(5000);
    p.on("pageerror",e=>errors.push(e.message));
    await p.route("**/*",r=>{
      if(new URL(r.request().url()).origin===origin)return r.continue();
      errors.push("Solicitud externa");return r.abort();
    });
    const go=async id=>p.locator(`a[href="?vista=${id}"]`).first().click();
    const fill=async (name,value)=>p.locator(`[name="${name}"]`).fill(value);
    const choose=async (name,value)=>p.locator(`[name="${name}"]`).selectOption(value);
    const action=async (id)=>{
      const [res]=await Promise.all([p.waitForResponse(x=>x.url().endsWith("/api/accion")),
                      p.locator(`form[data-action="${id}"] button`).click()]);
      assert.equal(res.status(),200,await res.text());
      await p.waitForFunction(()=>!document.querySelector("#group").disabled);
    };
    const shot=async name=>p.screenshot({path:path.join(out,name+".png"),fullPage:true});
    const widths=async (name,take=false)=>{
      for(const width of [1440,1024,820,768,390,320]){
        await p.setViewportSize({width,height:900});
        assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),name+" overflow at "+width);
        if(take)await shot(name+width);
      }
      await p.setViewportSize({width:1440,height:900});
    };
    await p.goto(origin);
    await p.waitForSelector("h1");
    await widths("inicio",true);
    await p.setViewportSize({width:390,height:844});
    await p.locator("#menu").click();
    await p.locator("nav").waitFor({state:"visible"});
    await p.keyboard.press("Escape");
    await p.locator("nav").waitFor({state:"hidden"});
    await p.setViewportSize({width:1440,height:900});
    await go("acta");await action("iniciar");
    await go("acta");await p.getByLabel("Motivo de pausa").fill("Control sintético de pausa");await action("pausar");
    await go("inicio");await go("flujo");assert.equal(await p.locator("form").count(),0);
    await go("acta");await p.locator('[name="confirmacion"]').check();await action("reanudar");
    await go("flujo");await action("flujo");await widths("flujo");
    await go("inicio");await go("purple");
    let i=0;
    for(const round of [["alerta","registro"],["registro","revision_manual","registro"],["revision_manual"]]){
      await action("ronda");
      for(const value of round)await choose("E-0"+(++i),value);
      await action("clasificar");
    }
    await p.getByText(/Blue acertó 6 de 6/).first().waitFor();
    await shot("purple");
    await go("casos");await choose("evento","E-01");await choose("severidad","SEV2");
    await fill("hechos","Prueba automática. Falta el ticket, consultar con el responsable ficticio.");
    await choose("decision","escalar");await choose("recuperacion","verificada");await action("caso");
    await go("inicio");await go("auditoria");await action("auditoria");await go("casos");
    await action("retest");await choose("dictamen","aceptar");await fill("residual","Aceptación simulada. Falta H-02.");
    await action("revision");await widths("casos");
    await go("cobertura");await p.reload();await p.getByText("13/13 unidades demostradas").waitFor();
    await shot("cobertura");await widths("cobertura");
    const [download]=await Promise.all([p.waitForEvent("download"),p.locator("a[download]").click()]);
    await download.saveAs(path.join(out,"evidencia.json"));
    await go("bitacora");await widths("bitacora");
    await go("biblioteca");await p.locator("#filter").fill("wazuh");
    assert.ok(await p.locator("#resources tbody tr").count()>=1);
    await widths("biblioteca");
    await p.locator("#group").selectOption("equipo-02");
    await p.getByText("Sin iniciar",{exact:true}).waitFor();
    await p.reload();await p.waitForSelector("#filter");assert.equal(await p.locator("#group").inputValue(),"equipo-02");
    assert.deepEqual(errors,[]);
    console.log("Chrome",b.version(),"· 6 anchos · práctica completa · 0 errores");
  }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
