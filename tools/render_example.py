import asyncio, sys
from playwright.async_api import async_playwright
CSS = """
*{margin:0;padding:0;box-sizing:border-box}
body{width:1200px;height:1200px;background:#0b0f17;font-family:'Inter',sans-serif;color:#e6edf3;
 display:flex;flex-direction:column;padding:90px 90px 70px;position:relative;overflow:hidden}
body:before{content:"";position:absolute;width:900px;height:900px;right:-300px;top:-300px;
 background:radial-gradient(circle,rgba(56,189,248,.18),transparent 65%)}
.tag{font:600 26px 'JetBrains Mono','DejaVu Sans Mono',monospace;color:#38bdf8;letter-spacing:2px;text-transform:uppercase;margin-bottom:34px}
h1{font:800 74px/1.08 'Inter';letter-spacing:-2px;margin-bottom:28px}
h1 em{font-style:normal;color:#f97316}
p.sub{font:400 32px/1.4 'Inter';color:#9aa7b4;margin-bottom:44px}
.code{background:#111827;border:1px solid #1f2937;border-radius:20px;padding:36px 40px;
 font:500 30px/1.6 'DejaVu Sans Mono',monospace;color:#e6edf3;white-space:pre}
.dots{display:flex;gap:12px;margin-bottom:24px}.dots i{width:16px;height:16px;border-radius:50%;background:#374151}
.k{color:#c084fc}.s{color:#86efac}.c{color:#6b7280}.r{color:#f87171}.g{color:#4ade80}.y{color:#fbbf24}
.del{background:rgba(248,113,113,.12);display:block}.add{background:rgba(74,222,128,.12);display:block}
.foot{display:flex;justify-content:space-between;align-items:center;font:600 28px 'Inter';color:#9aa7b4}
.brand{display:flex;align-items:center;gap:14px;color:#e6edf3}.brand b{width:34px;height:34px;border-radius:9px;
 background:linear-gradient(135deg,#38bdf8,#6366f1)}
.big{font:800 120px/1 'Inter';letter-spacing:-4px;margin:10px 0 30px}
.big s{color:#6b7280;text-decoration-thickness:6px}
.bars div{display:flex;align-items:center;gap:24px;margin-bottom:22px;font:500 30px 'DejaVu Sans Mono',monospace;color:#9aa7b4}
.bars span{height:38px;border-radius:8px;background:linear-gradient(90deg,#38bdf8,#6366f1)}
"""
def page(body):
    return f"<html><head><style>{CSS}</style></head><body><div style='margin:auto 0'>{body}</div><div class='foot'><div class='brand'><b></b>PowerTraces</div><div>powertraces.com</div></div></body></html>"
P = {
"01-resilience": page("""<div class='tag'>.NET · HttpClient · LLM</div>
<h1>Your AI calls might be <em>cut off at 30s</em> and billed twice.</h1>
<p class='sub'>The default resilience handler: 10s attempts · 30s total · retries.</p>
<div class='code'><div class='dots'><i></i><i></i><i></i></div>builder.Services
    .AddHttpClient&lt;<span class='y'>AiClient</span>&gt;()
    .<span class='g'>RemoveAllResilienceHandlers</span>();
<span class='c'>// opt out for slow or costly clients</span></div>"""),
"02-prices": page("""<div class='tag'>LLM cost · Lessons learned</div>
<h1>Never <em>hand-type</em> your LLM price list.</h1>
<p class='sub'>Ours had a price at 2× the real one, and new models costing "$0".</p>
<div class='code'><div class='dots'><i></i><i></i><i></i></div><span class='del'><span class='r'>- cache_read:  $0.20 / MTok</span></span><span class='add'><span class='g'>+ cache_read:  $0.10 / MTok</span></span><span class='del'><span class='r'>- new_model:   (missing) → $0</span></span><span class='add'><span class='g'>+ source:      generated daily</span></span></div>"""),
"03-confession": page("""<div class='tag'>Build in public · A bug we shipped</div>
<h1>Our savings tool promised to save <em>more than the whole bill.</em></h1>
<div class='big'><s>$9.68</s> → $0.00</div>
<p class='sub'>Bill ÷ 30 days. Savings ÷ 12 days of real calls.<br>Same screen, two definitions of "a month".</p>"""),
"04-forced-tool": page("""<div class='tag'>Claude API · Upgrade gotcha</div>
<h1>Forcing a tool call? Newer models return a <em>400.</em></h1>
<div class='code'><div class='dots'><i></i><i></i><i></i></div><span class='r'>400</span> tool_choice: type "tool" and "any"
    are not supported for this model

<span class='c'>// fix</span>
<span class='k'>tool_choice</span>: { type: <span class='s'>"auto"</span> }
<span class='c'>// + name the tool in the prompt</span>
<span class='c'>// + handle a plain-text answer</span></div>"""),
"05-bill-why": page("""<div class='tag'>AI cost · Observability</div>
<h1>Your LLM bill says <em>how much.</em><br>Not why.</h1>
<p class='sub'>Every call priced by model, agent, tool and customer.</p>
<div class='bars'><div>agent&nbsp;&nbsp;&nbsp;<span style='width:560px'></span></div><div>tool&nbsp;&nbsp;&nbsp;&nbsp;<span style='width:380px'></span></div><div>model&nbsp;&nbsp;&nbsp;<span style='width:460px'></span></div><div>customer<span style='width:260px'></span></div></div>"""),
}
async def main():
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":1200,"height":1200})
        for n,h in P.items():
            await pg.set_content(h); await pg.wait_for_timeout(200)
            await pg.screenshot(path=f"/home/claude/imgs/{n}.png")
        await b.close()
asyncio.run(main())
