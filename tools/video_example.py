"""Example branded animated video (1080x1080, 30 fps, 16 s) for LinkedIn.

The page draws every frame from setFrame(t); Playwright screenshots each frame
as JPEG and pipes it to ffmpeg. Brand CSS, fonts and logo come from
render_brand.py. Characters are simple original SVGs in brand colours.

  python3 video_example.py stills   # 4 test frames to check the layout
  python3 video_example.py          # full render to cx-usecase.mp4
"""
import asyncio, subprocess, sys, os
import asyncio, subprocess, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_brand as rb
from playwright.async_api import async_playwright

W = 1080; FPS = 30; DUR = 16.0
SHOPPER = """<svg id="shopper" viewBox="0 0 120 170" width="160" height="227">
 <rect x="30" y="72" width="60" height="70" rx="22" fill="#FFC94A"/>
 <rect x="38" y="138" width="14" height="28" rx="7" fill="#FFF6E5"/><rect x="68" y="138" width="14" height="28" rx="7" fill="#FFF6E5"/>
 <circle cx="60" cy="42" r="32" fill="#FFF6E5"/>
 <circle cx="49" cy="40" r="4" fill="#14171f"/><circle cx="71" cy="40" r="4" fill="#14171f"/>
 <path id="mouth" d="M48 54 Q60 64 72 54" stroke="#14171f" stroke-width="4" fill="none" stroke-linecap="round"/>
 <g id="cart" transform="translate(84 96)"><path d="M0 0 h8 l6 22 h22 l5 -16 h-30" stroke="#FFF6E5" stroke-width="4" fill="none" stroke-linejoin="round"/>
 <circle cx="16" cy="30" r="4" fill="#FFF6E5"/><circle cx="32" cy="30" r="4" fill="#FFF6E5"/></g>
</svg>"""
DEV = """<svg id="dev" viewBox="0 0 160 190" width="240" height="285">
 <path d="M30 190 V120 a50 50 0 0 1 100 0 V190z" fill="#FF6F59"/>
 <circle cx="80" cy="62" r="38" fill="#FFF6E5"/>
 <path d="M42 56 a38 38 0 0 1 76 0 q-20 -14 -38 -10 q-22 -6 -38 10z" fill="#14171f"/>
 <circle cx="66" cy="66" r="4.5" fill="#14171f"/><circle cx="94" cy="66" r="4.5" fill="#14171f"/>
 <path d="M68 82 Q80 90 92 82" stroke="#14171f" stroke-width="4" fill="none" stroke-linecap="round"/>
 <rect x="40" y="128" width="80" height="50" rx="6" fill="#14171f"/><circle cx="80" cy="153" r="7" fill="#FFC94A"/>
</svg>"""
NODES = [("home",170),("product",410),("cart",650),("payment",890)]
html = f"""<html><head><meta charset='utf-8'><style>{rb.CSS}
body{{width:{W}px;height:{W}px;padding:0;display:block}}
.r1{{width:700px;height:700px;right:-300px;top:-280px}}
#head{{position:absolute;left:80px;right:80px;top:130px}}
#tag{{position:absolute;left:80px;top:72px}}
.h{{position:absolute;left:0;right:0;top:0;font:700 78px/1.04 'Familjen';letter-spacing:-2px;color:#FFF6E5}}
.h em{{font-style:normal;color:#FFC94A}}
#journey{{position:absolute;left:0;top:0;width:{W}px;height:{W}px}}
.line{{position:absolute;top:702px;left:170px;width:720px;height:8px;border-radius:4px;background:rgba(255,246,229,.25)}}
#fill{{position:absolute;top:702px;left:170px;height:8px;border-radius:4px;background:#FFC94A;width:0}}
.node{{position:absolute;top:688px;width:36px;height:36px;margin-left:-18px;border-radius:50%;background:#2350F5;border:7px solid #FFF6E5}}
.lbl{{position:absolute;top:744px;width:200px;margin-left:-100px;text-align:center;font:700 26px 'JBM';color:#FFF6E5;letter-spacing:1px}}
#shopper{{position:absolute;top:470px;margin-left:-80px}}
.ring2{{position:absolute;top:706px;left:890px;border:5px solid #FF6F59;border-radius:50%}}
#bubble{{position:absolute;top:830px;right:60px;background:#FFF6E5;color:#14171f;border-radius:18px;padding:22px 30px;font:700 28px 'Inter';box-shadow:0 20px 50px rgba(10,20,90,.35)}}
#bubble i{{display:inline-block;width:16px;height:16px;border-radius:50%;background:#FF6F59;margin-right:14px}}
#bubble span{{font:400 26px 'JBM';color:#6b7080}}
#panel{{position:absolute;left:330px;right:70px;top:520px}}
.code .row{{display:flex;align-items:center;gap:22px;margin:16px 0}}
.code .row b{{flex:none;width:270px;font:700 26px 'JBM';white-space:nowrap}}
.bar{{height:30px;border-radius:8px;background:#e6dcc8}}
#dev{{position:absolute;left:50px;top:640px}}
#fixfirst{{position:absolute;white-space:nowrap;font:700 24px 'JBM';color:#14171f;background:#FFC94A;padding:8px 16px;border-radius:10px}}
#end{{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center;padding:0 90px}}
#end .brand{{margin-bottom:60px}} #end .brand svg{{width:90px;height:90px}} #end .brand span{{font-size:58px}}
#end h2{{font:700 86px/1.02 'Familjen';letter-spacing:-3px;color:#FFF6E5;margin-bottom:34px}} #end h2 em{{font-style:normal;color:#FFC94A}}
#end p{{font:500 34px 'Inter';color:#DCE3FF;margin-bottom:14px}} #end .url{{font:700 32px 'JBM';color:#FFC94A}}
</style></head><body>
<div class='ring r1'></div><div class='ring r2'></div><div class='dot'></div><div class='ring r3'></div>
<div class='tag' id='tag'>Use case · Customer experience</div>
<div id='head'><div class='h' id='h1'>A customer heads to <em>checkout…</em></div>
<div class='h' id='h2'>…and payment <em>times out.</em></div>
<div class='h' id='h3'>Price each failure by the <em>orders it interrupted.</em></div></div>
<div id='journey'><div class='line'></div><div id='fill'></div>
{''.join(f"<div class='node' id='n{i}' style='left:{x}px'></div><div class='lbl' style='left:{x}px'>{n}</div>" for i,(n,x) in enumerate(NODES))}
{''.join(f"<div class='ring2' id='rr{i}'></div>" for i in range(3))}
{SHOPPER}
<div id='bubble'><i></i>Payment failed. <span>payments.charge timed out</span></div></div>
{DEV}
<div id='panel'><div class='code'><div class='dots'><i></i><i></i><i></i></div><span class='c'>// revenue at risk, per failure</span>
<div class='row'><b class='r'>payment timeout</b><div class='bar' id='b0' style='background:#FF6F59'></div></div><div class='row'><b>slow search</b><div class='bar' id='b1'></div></div><div class='row'><b>broken coupon</b><div class='bar' id='b2'></div></div></div>
<div id='fixfirst'>↓ fix first</div></div>
<div id='end'><div class='brand'>{rb.LOGO}<span>Power<b>Traces</b></span></div>
<h2>Which bug is <em>costing us orders?</em></h2><p>Journeys, session replay and revenue at risk, per failure.</p>
<p class='url'>powertraces.com/products/customer-experience</p></div>
<script>
const $=id=>document.getElementById(id);
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const e=x=>{{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}};
const win=(t,a,b)=>e((t-a)/(b-a));
function show(el,o,dy){{el.style.opacity=o;el.style.transform=`translateY(${{(1-o)*(dy||30)}}px)`}}
window.setFrame=function(t){{
 show($('tag'), win(t,.1,.6)*(1-win(t,11.6,12.1)));
 show($('h1'), win(t,.2,.8)*(1-win(t,3.7,4.1)));
 show($('h2'), win(t,4.1,4.6)*(1-win(t,7.7,8.1)));
 show($('h3'), win(t,8.2,8.8)*(1-win(t,11.6,12.1)));
 // shopper walk with pauses at nodes
 const xs=[170,410,650,890]; let x=170;
 const segs=[[.8,1.6,0],[1.9,2.7,1],[3.0,3.8,2]];
 for(const [a,b,i] of segs){{ if(t>=a) x=xs[i]+(xs[i+1]-xs[i])*win(t,a,b); }}
 const bob = (t<3.8)? Math.abs(Math.sin(t*9))*-8 : 0;
 const shake = (t>4.3&&t<7.5)? Math.sin(t*40)*4 : 0;
 const sh=$('shopper'); sh.style.left=(x+shake)+'px'; sh.style.transform=`translateY(${{bob}}px)`;
 $('fill').style.width=(x-170)+'px';
 for(let i=0;i<4;i++){{ $('n'+i).style.background = (i==3&&t>4)?'#FF6F59':(x>=xs[i]-1?'#FFC94A':'#2350F5'); }}
 $('mouth').setAttribute('d', t>4.2? 'M48 60 Q60 50 72 60':'M48 54 Q60 64 72 54');
 for(let i=0;i<3;i++){{ const p=((t-4.4-i*.33)%1+1)%1; const on=t>4.4+i*.33&&t<7.6; const r=on?24+p*120:0;
   const g=$('rr'+i); g.style.width=g.style.height=2*r+'px'; g.style.marginLeft=g.style.marginTop=(-r)+'px'; g.style.opacity=on?(1-p):0; }}
 show($('bubble'), win(t,4.6,5.1)*(1-win(t,7.7,8.1)));
 const j=$('journey'); j.style.opacity=1-win(t,7.8,8.3);
 const d=$('dev'); const dp=win(t,8.4,9.0)*(1-win(t,11.6,12.1)); d.style.opacity=dp; d.style.transform=`translateX(${{(1-dp)*-80}}px)`;
 show($('panel'), win(t,8.6,9.2)*(1-win(t,11.6,12.1)));
 [[0,290],[1,170],[2,90]].forEach(([i,w],k)=>{{ $('b'+i).style.width=(w*win(t,9.3+k*.25,10.1+k*.25))+'px'; }});
 const ff=$('fixfirst'); ff.style.opacity=win(t,10.5,10.9); ff.style.left='300px'; ff.style.top='-58px';
 show($('end'), win(t,12.2,12.9), 40);
}};
</script></body></html>"""
open('cx.html','w').write(html)

async def main(out, only=None):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome")
        pg = await b.new_page(viewport={"width":W,"height":W})
        await pg.goto('file://' + os.path.abspath('cx.html')); await pg.evaluate("document.fonts.ready")
        if only:
            for t in only:
                await pg.evaluate(f"setFrame({t})"); await pg.screenshot(path=f"still_{t}.png")
            await b.close(); return
        tmp = out + '.part.mp4'
        ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',tmp], stdin=subprocess.PIPE)
        n = int(DUR*FPS)
        for i in range(n):
            await pg.evaluate(f"setFrame({i/FPS})")
            ff.stdin.write(await pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close(); rc = ff.wait(); await b.close()
        if rc == 0: os.replace(tmp, out)
        print('rc', rc)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills':
        asyncio.run(main(None, [2.4, 5.5, 10.8, 14]))
    else:
        asyncio.run(main('cx-usecase.mp4'))
