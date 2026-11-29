from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    for w,h,m in [(1200,820,'2'),(390,760,'1')]:
        pg=b.new_page(viewport={'width':w,'height':h}); pg.goto('http://localhost:8767/#p17'); pg.evaluate(f"localStorage.setItem('iqra-mode','{m}')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1200)
        print(pg.evaluate("[...document.querySelectorAll('.page')].map(p=>p.dataset.page+':'+p.className+':'+Math.round(p.getBoundingClientRect().left)+'-'+Math.round(p.getBoundingClientRect().right))"), pg.evaluate("document.documentElement.scrollWidth<=innerWidth"))
        pg.screenshot(path=f'/home/claude/tools/edge-{w}.png'); pg.close()
    b.close()
