from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']); pg=b.new_page(viewport={'width':1300,'height':850},device_scale_factor=2)
    import json
    rub=json.load(open('public/data/meta.json'))['rub'] if False else None
    out=[]
    for p in (5,7,9,11,22):
        pg.goto(f'http://localhost:8767/#p{p}'); pg.reload(); pg.wait_for_selector('g.word .hit'); pg.wait_for_timeout(700)
        for i,h in enumerate(pg.query_selector_all('.mtab')):
            tx=h.inner_text().replace('\n',' | '); f=f'/home/claude/tools/tab-{p}-{i}.png'; h.screenshot(path=f); out.append(f); print(p,tx)
    from PIL import Image
    ims=[Image.open(f) for f in out]; o=Image.new('RGB',(sum(i.width+10 for i in ims),max(i.height for i in ims)),'white'); x=0
    for i in ims: o.paste(i,(x,0)); x+=i.width+10
    o.save('/home/claude/tools/tabs.png'); b.close()
