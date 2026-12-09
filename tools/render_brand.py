"""PowerTraces brand image template for social posts (1200x1200 PNG).

Brand (from powertraces/powertraces assets/): blue #2350F5, cream #FFF6E5,
yellow #FFC94A, coral #FF6F59. Display font Familjen Grotesk, mono JetBrains Mono.

Usage: python3 render_brand.py out_dir
Edit P below: each entry is the body HTML. Use:
  <div class='tag'>..</div>  <h1>.. <em>highlight</em></h1>  <p class='sub'>..</p>
  <div class='code'><div class='dots'><i></i><i></i><i></i></div>...</div>
  code spans: c=comment k=keyword s=string r=error g=ok y=warn
"""
import asyncio, base64, os, sys
from playwright.async_api import async_playwright
HERE = os.path.dirname(os.path.abspath(__file__))
def b64(f): return base64.b64encode(open(os.path.join(HERE, 'fonts', f), 'rb').read()).decode()
LOGO = open(os.path.join(HERE, 'logo.svg')).read()
CSS = f"""
@font-face{{font-family:'Familjen';src:url(data:font/woff2;base64,{b64('familjen-grotesk-latin.woff2')}) format('woff2');font-weight:400 700}}
@font-face{{font-family:'JBM';src:url(data:font/ttf;base64,{b64('JetBrainsMono-Regular.ttf')}) format('truetype');font-weight:400}}
@font-face{{font-family:'JBM';src:url(data:font/ttf;base64,{b64('JetBrainsMono-Bold.ttf')}) format('truetype');font-weight:700}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1200px;height:1200px;background:#2350F5;font-family:'Inter',sans-serif;color:#FFF6E5;
 display:flex;flex-direction:column;padding:84px 90px 72px;position:relative;overflow:hidden}}
.ring{{position:absolute;border-radius:50%;border-style:solid;border-color:rgba(255,255,255,.13)}}
.r1{{width:760px;height:760px;right:-330px;top:-300px;border-width:70px}}
.r2{{width:420px;height:420px;right:-160px;top:-130px;border-width:60px;border-color:rgba(120,110,230,.35)}}
.dot{{position:absolute;width:120px;height:120px;border-radius:50%;background:rgba(120,90,220,.45);right:30px;top:20px}}
.r3{{width:520px;height:520px;left:-300px;bottom:-320px;border-width:60px}}
main{{margin:auto 0;position:relative}}
.tag{{display:inline-block;font:700 24px 'JBM',monospace;color:#FFC94A;letter-spacing:1.5px;text-transform:uppercase;margin-bottom:30px}}
h1{{font:700 80px/1.02 'Familjen';letter-spacing:-2.5px;margin-bottom:26px;color:#FFF6E5}}
h1 em{{font-style:normal;color:#FFC94A}}
p.sub{{font:500 31px/1.4 'Inter';color:#DCE3FF;margin-bottom:40px}}
.code{{background:#FFF6E5;border-radius:22px;padding:30px 38px 34px;box-shadow:0 24px 60px rgba(10,20,90,.35);
 font:400 28px/1.6 'JBM',monospace;color:#14171f;white-space:pre}}
.dots{{display:flex;gap:11px;margin-bottom:18px}}.dots i{{width:15px;height:15px;border-radius:50%;background:#e6dcc8}}
.dots i:first-child{{background:#FF6F59}}
.c{{color:#8a8f9c}}.k{{color:#2350F5;font-weight:700}}.s{{color:#1f7a52}}.r{{color:#D9432B;font-weight:700}}.g{{color:#1f7a52;font-weight:700}}.y{{color:#A86400;font-weight:700}}
.del{{background:rgba(255,111,89,.16);display:block}}.add{{background:rgba(31,122,82,.12);display:block}}
.big{{font:700 120px/1 'Familjen';letter-spacing:-4px;margin:10px 0 30px}}.big s{{color:#9fb0ff}}
.foot{{display:flex;justify-content:space-between;align-items:center;font:600 27px 'Inter';color:#DCE3FF;position:relative}}
.brand{{display:flex;align-items:center;gap:14px;font:700 36px 'Familjen';letter-spacing:-.5px;color:#FFF6E5}}
.brand svg{{width:54px;height:54px}}.brand b{{color:#FFC94A;font-weight:700}}
"""
def page(body):
    return (f"<html><head><style>{CSS}</style></head><body>"
            "<div class='ring r1'></div><div class='ring r2'></div><div class='dot'></div><div class='ring r3'></div>"
            f"<main>{body}</main>"
            f"<div class='foot'><div class='brand'>{LOGO}<span>Power<b>Traces</b></span></div><div>powertraces.com</div></div></body></html>")

async def render(P, out):
    os.makedirs(out, exist_ok=True)
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1200,"height":1200})
        for n,h in P.items():
            await pg.set_content(page(h)); await pg.evaluate("document.fonts.ready"); await pg.wait_for_timeout(300)
            await pg.screenshot(path=os.path.join(out, f"{n}.png"))
        await b.close()

P = {
"example": """<div class='tag'>Use case · Reliability</div>
<h1>Errors after a deploy? <em>Find the change.</em></h1>
<div class='code'><div class='dots'><i></i><i></i><i></i></div><span class='c'>// 1. trace</span>
browser → API → database</div>""",
}
if __name__ == "__main__":
    asyncio.run(render(P, sys.argv[1] if len(sys.argv) > 1 else "out"))
