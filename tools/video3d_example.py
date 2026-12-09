"""Example branded video with 3D characters (1080x1080, 30 fps, 18 s) for LinkedIn.
Copy this file for a new video; keep chars3d.js and render_brand.py next to it.
The characters (shopper kind 0, developer kind 1) are raymarched in WebGL;
set their pose per frame: yaw, phase+amp (walk cycle, drive phase from distance),
bob, mood (0 happy, 1 upset), tap (arm tapping), breathe, type_, headTilt.
Characters are raymarched in WebGL (chars3d.js); everything else is HTML/CSS in the brand.
  python3 cx3d.py stills   -> test frames      python3 cx3d.py   -> cx3d.mp4"""
import asyncio, subprocess, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import render_brand as rb
from playwright.async_api import async_playwright
W, FPS, DUR = 1080, 30, 18.0
CHROME_ARGS = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"]
NODES = [("home",170),("product",410),("cart",650),("payment",890)]
html = f"""<html><head><meta charset='utf-8'><style>{rb.CSS}
body{{width:{W}px;height:{W}px;padding:0;display:block}}
.r1{{width:700px;height:700px;right:-300px;top:-280px}}
#tag{{position:absolute;left:80px;top:72px}}
#head{{position:absolute;left:80px;right:80px;top:130px}}
.h{{position:absolute;left:0;right:0;top:0;font:700 78px/1.04 'Familjen';letter-spacing:-2px;color:#FFF6E5}}
.h em{{font-style:normal;color:#FFC94A}}
#journey{{position:absolute;inset:0}}
.line{{position:absolute;top:762px;left:170px;width:720px;height:8px;border-radius:4px;background:rgba(255,246,229,.25)}}
#fill{{position:absolute;top:762px;left:170px;height:8px;border-radius:4px;background:#FFC94A;width:0}}
.node{{position:absolute;top:748px;width:36px;height:36px;margin-left:-18px;border-radius:50%;background:#2350F5;border:7px solid #FFF6E5}}
.lbl{{position:absolute;top:800px;width:200px;margin-left:-100px;text-align:center;font:700 26px 'JBM';color:#FFF6E5;letter-spacing:1px}}
canvas{{position:absolute}}
#cs{{width:300px;height:420px;top:{766-420+36}px;margin-left:-150px}}
#cd{{width:300px;height:420px;left:20px;top:{1040-420+36}px}}
.shadow{{position:absolute;width:150px;height:30px;margin-left:-75px;border-radius:50%;background:radial-gradient(closest-side,rgba(10,20,90,.45),rgba(10,20,90,0))}}
#ss{{top:752px}} #sd{{left:95px;top:1025px}}
.ring2{{position:absolute;top:766px;left:890px;border:5px solid #FF6F59;border-radius:50%}}
#bubble{{position:absolute;top:880px;right:60px;background:#FFF6E5;color:#14171f;border-radius:18px;padding:22px 30px;font:700 28px 'Inter';box-shadow:0 20px 50px rgba(10,20,90,.35)}}
#bubble i{{display:inline-block;width:16px;height:16px;border-radius:50%;background:#FF6F59;margin-right:14px}}
#bubble span{{font:400 26px 'JBM';color:#6b7080}}
#panel{{position:absolute;left:330px;right:70px;top:520px}}
.code .row{{display:flex;align-items:center;gap:22px;margin:16px 0}}
.code .row b{{flex:none;width:270px;font:700 26px 'JBM';white-space:nowrap}}
.bar{{height:30px;border-radius:8px;background:#e6dcc8}}
#fixfirst{{position:absolute;left:300px;top:-58px;white-space:nowrap;font:700 24px 'JBM';color:#14171f;background:#FFC94A;padding:8px 16px;border-radius:10px}}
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
<div class='shadow' id='ss'></div><canvas id='cs' width='600' height='840'></canvas>
<div id='bubble'><i></i>Payment failed. <span>payments.charge timed out</span></div></div>
<div id='devwrap'><div class='shadow' id='sd'></div><canvas id='cd' width='600' height='840'></canvas></div>
<div id='panel'><div class='code'><div class='dots'><i></i><i></i><i></i></div><span class='c'>// revenue at risk, per failure</span>
<div class='row'><b class='r'>payment timeout</b><div class='bar' id='b0' style='background:#FF6F59'></div></div><div class='row'><b>slow search</b><div class='bar' id='b1'></div></div><div class='row'><b>broken coupon</b><div class='bar' id='b2'></div></div></div>
<div id='fixfirst'>↓ fix first</div></div>
<div id='end'><div class='brand'>{rb.LOGO}<span>Power<b>Traces</b></span></div>
<h2>Which bug is <em>costing us orders?</em></h2><p>Journeys, session replay and revenue at risk, per failure.</p>
<p class='url'>powertraces.com/products/customer-experience</p></div>
<script src='file://{HERE}/chars3d.js'></script>
<script>
const $=id=>document.getElementById(id);
const cl=(v,a=0,b=1)=>Math.min(b,Math.max(a,v));
const e=x=>{{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}};
const es=x=>{{x=cl(x);return x*x*(3-2*x)}};
const win=(t,a,b)=>e((t-a)/(b-a));
function show(el,o,dy){{el.style.opacity=o;el.style.transform=`translateY(${{(1-o)*(dy||30)}}px)`}}
const S=makeChar($('cs'),0), D=makeChar($('cd'),1);
const xs=[170,410,650,890], segs=[[.5,1.6,0],[1.9,3.0,1],[3.3,4.4,2]];
// walking uses smoothstep so speed ramps in and out; legs follow distance travelled
function shopX(t){{let x=170;for(const [a,b,i] of segs){{if(t>=a)x=xs[i]+(xs[i+1]-xs[i])*es((t-a)/(b-a));}}return x;}}
window.setFrame=function(t){{
 show($('tag'), win(t,.1,.6)*(1-win(t,12.5,13.0)));
 show($('h1'), win(t,.2,.8)*(1-win(t,4.5,4.9)));
 show($('h2'), win(t,4.9,5.4)*(1-win(t,8.0,8.4)));
 show($('h3'), win(t,8.7,9.3)*(1-win(t,12.5,13.0)));
 const x=shopX(t), v=(shopX(t+.02)-shopX(t-.02))/.04;
 const amp=cl(Math.abs(v)/260), phase=(x-170)/120*2*Math.PI;
 $('cs').style.left=x+'px'; $('ss').style.left=x+'px';
 $('ss').style.transform=`scaleX(${{1-.15*amp*Math.abs(Math.sin(phase))}})`;
 $('fill').style.width=(x-170)+'px';
 for(let i=0;i<4;i++) $('n'+i).style.background=(i==3&&t>5.0)?'#FF6F59':(x>=xs[i]-1?'#FFC94A':'#2350F5');
 const fail=win(t,5.0,5.5), turn=win(t,4.5,5.0);
 const tap=(t>5.3&&t<7.9)?(t-5.3):0;
 S({{yaw:-0.7+0.55*turn, phase, amp, bob:.035*amp*Math.abs(Math.cos(phase)), mood:fail, tap, breathe:Math.sin(t*2.2), headTilt:.12*fail}});
 for(let i=0;i<3;i++){{const p=((t-5.4-i*.33)%1+1)%1;const on=t>5.4+i*.33&&t<7.9;const r=on?24+p*120:0;
   const g=$('rr'+i);g.style.width=g.style.height=2*r+'px';g.style.marginLeft=g.style.marginTop=(-r)+'px';g.style.opacity=on?(1-p):0;}}
 show($('bubble'), win(t,5.5,6.0)*(1-win(t,8.0,8.4)));
 $('journey').style.opacity=1-win(t,8.1,8.6);
 const dp=win(t,8.7,9.4)*(1-win(t,12.5,13.0));
 $('devwrap').style.opacity=dp; $('devwrap').style.transform=`translateX(${{(1-dp)*-90}}px)`;
 if(dp>0) D({{yaw:-0.45, type_:t, breathe:Math.sin(t*2.2), headTilt:.06*Math.sin(t*1.3)}});
 show($('panel'), win(t,9.0,9.6)*(1-win(t,12.5,13.0)));
 [[0,290],[1,170],[2,90]].forEach(([i,w],k)=>{{$('b'+i).style.width=(w*win(t,9.8+k*.3,10.8+k*.3))+'px';}});
 const ff=win(t,11.2,11.6); $('fixfirst').style.opacity=ff; $('fixfirst').style.transform=`translateY(${{(1-ff)*12}}px) scale(${{.9+.1*ff}})`;
 show($('end'), win(t,13.2,13.9), 40);
}};
</script></body></html>"""
open(os.path.join(os.getcwd(),'cx3d.html'),'w').write(html)

async def main(out=None, stills=None):
    async with async_playwright() as pw:
        b = await pw.chromium.launch(executable_path="/usr/bin/google-chrome", args=CHROME_ARGS)
        pg = await b.new_page(viewport={"width":W,"height":W})
        pg.on('pageerror', lambda e: print('ERR', e))
        await pg.goto('file://'+os.path.join(os.getcwd(),'cx3d.html')); await pg.evaluate("document.fonts.ready")
        if stills:
            for t in stills:
                await pg.evaluate(f"setFrame({t})"); await pg.screenshot(path=f"still_{t}.png")
            await b.close(); return
        tmp = out + '.part.mp4'
        ff = subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-',
            '-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',tmp], stdin=subprocess.PIPE)
        for i in range(int(DUR*FPS)):
            await pg.evaluate(f"setFrame({i/FPS})")
            ff.stdin.write(await pg.screenshot(type='jpeg', quality=92))
        ff.stdin.close(); rc = ff.wait(); await b.close()
        if rc == 0: os.replace(tmp, out)
        print('rc', rc)
if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'stills': asyncio.run(main(stills=[1.2, 6.4, 11.8, 15]))
    else: asyncio.run(main('cx3d.mp4'))
