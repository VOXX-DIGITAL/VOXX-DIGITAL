from pathlib import Path
from datetime import datetime, timezone
from io import BytesIO
from PIL import Image, ImageDraw, ImageFont
from playwright.sync_api import sync_playwright
PROJECTS = ['https://voxx.in', 'https://voxxadminconsole.netlify.app', 'https://portfoliovox.vercel.app', 'https://lovorameowbysisirey.vercel.app', 'https://ratanchinese.vercel.app']
OUT=Path('assets/nexus/live-v72')
OUT.mkdir(parents=True,exist_ok=True)
font=ImageFont.truetype('DejaVuSans.ttf',17)
with sync_playwright() as p:
    browser=p.chromium.launch()
    for i,url in enumerate(PROJECTS,1):
        context=browser.new_context(viewport={'width':1280,'height':800},device_scale_factor=1)
        try:
            page=context.new_page()
            response=page.goto(url,wait_until='domcontentloaded',timeout=45000)
            if not response or response.status>=400: raise RuntimeError('HTTP failure')
            page.wait_for_timeout(2500)
            desktop=Image.open(BytesIO(page.screenshot(timeout=20000,animations='disabled'))).convert('RGB')
            page.set_viewport_size({'width':390,'height':844})
            page.reload(wait_until='domcontentloaded',timeout=45000)
            page.wait_for_timeout(2000)
            mobile=Image.open(BytesIO(page.screenshot(timeout=20000,animations='disabled'))).convert('RGB')
            canvas=Image.new('RGB',(1100,570),'#151622');d=ImageDraw.Draw(canvas)
            d.rounded_rectangle((5,5,1095,565),radius=18,outline='#75649a',width=2)
            for x,c in [(25,'#ff6058'),(44,'#ffbd2e'),(63,'#28c840')]: d.ellipse((x,19,x+10,29),fill=c)
            d.text((550,24),url,font=font,anchor='mm',fill='#ddd8ec')
            desktop.thumbnail((810,490));mobile.thumbnail((235,490))
            canvas.paste(desktop,(15,48));canvas.paste(mobile,(850,48))
            d.text((550,550),datetime.now(timezone.utc).strftime('Captured %Y-%m-%d %H:%M UTC'),font=font,anchor='mm',fill='#b9a8df')
            tmp=OUT/f'project-{i}.tmp';canvas.save(tmp,format='WEBP',quality=80);tmp.replace(OUT/f'project-{i}.webp')
        except Exception as e: print(f'Capture {i} failed; retaining previous image: {e}')
        finally: context.close()
    browser.close()
