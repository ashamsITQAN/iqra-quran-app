from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw
JS = """(variant)=>{
  document.querySelectorAll('.rk').forEach(n=>n.remove());
  const art=document.querySelector('.art'); art.style.position='relative';
  for (const key of ['2:7']) {
    const mk=document.querySelector(`.art svg g.ayah-mark[data-ayah-key="${key}"]`); if(!mk) continue;
    const r=mk.getBoundingClientRect(), a=art.getBoundingClientRect();
    const d=document.createElement('div'); d.className='rk'; d.style.cssText='position:absolute;pointer-events:none;';
    if (variant==='A'||variant==='C') { d.textContent='ع'; d.style.cssText+=`left:${r.left-a.left+r.width/2-9}px;top:${r.top-a.top-15}px;width:18px;text-align:center;font:700 15px/1 Amiri,serif;color:var(--accent)`; art.appendChild(d); }
    if (variant==='B'||variant==='C') { const c=document.createElement('div'); c.className='rk'; c.style.cssText=`position:absolute;pointer-events:none;left:${r.left-a.left-3}px;top:${r.top-a.top-3}px;width:${r.width+6}px;height:${r.height+6}px;border-radius:50%;background:var(--accent);opacity:.28;box-shadow:0 0 0 2px var(--accent)`; art.appendChild(c); }
  }
}"""
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); shots=[]
    for theme in ('light','dark'):
        cx=b.new_context(viewport={'width':390,'height':800},device_scale_factor=3,is_mobile=True,has_touch=True,color_scheme=theme); pg=cx.new_page()
        pg.goto('http://localhost:8767/#p3'); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(900)
        for v in ('A','B','C'):
            pg.evaluate(JS,v); pg.wait_for_timeout(150); f=f'/home/claude/tools/ruku-{theme}-{v}.png'
            pg.screenshot(path=f,clip={'x':0,'y':80,'width':390,'height':215}); shots.append((f,theme,v))
        if theme=='light':
            pg.evaluate(JS,'C'); pg.screenshot(path='/home/claude/tools/ruku-page.png')
        cx.close()
    b.close()
ims=[Image.open(f) for f,_,_ in shots]; w,h=ims[0].size
o=Image.new('RGB',(w*2+30,h*3+40),'white')
for i,(im,(f,theme,v)) in enumerate(zip(ims,shots)):
    o.paste(im,((0 if theme=='light' else w+30),(i%3)*(h+20)))
o=o.resize((o.width//2,o.height//2)); o.save('/home/claude/tools/ruku-mock.png'); print(o.size)
