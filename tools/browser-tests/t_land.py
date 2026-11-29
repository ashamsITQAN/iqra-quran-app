from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    pg=b.new_page(viewport={'width':844,'height':390},device_scale_factor=2); pg.goto('http://localhost:8767/#p17'); pg.evaluate("localStorage.setItem('iqra-mode','auto');localStorage.setItem('iqra-touch','ayah')"); pg.reload(); pg.wait_for_selector('g.word'); pg.wait_for_timeout(1500)
    print(pg.evaluate("(()=>{const p=document.querySelector('.page').getBoundingClientRect(),st=document.querySelector('.page').parentElement.parentElement;return [document.querySelectorAll('.page:not(.blank)').length,Math.round(p.width),Math.round(p.height),st.id,st.scrollHeight,st.clientHeight]})()"))
    pg.screenshot(path='/home/claude/tools/land-page.png')
    pg.locator('g.ayah-mark[data-ayah-key="2:109"]').first.click(force=True); pg.wait_for_timeout(1500)
    print(pg.evaluate("(()=>{const s=document.querySelector('#sheet').getBoundingClientRect(),b=document.querySelector('#sh-body');return [Math.round(s.width),Math.round(s.height),b.clientHeight,b.scrollHeight,document.querySelector('.ayah-block').clientHeight]})()"))
    pg.screenshot(path='/home/claude/tools/land-sheet.png'); b.close()
