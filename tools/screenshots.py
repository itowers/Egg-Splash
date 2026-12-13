# Screenshots da loja (iPhone 6,3", 1206x2622, em ingles) com o bot do jogo: python3 tools/screenshots.py (Playwright). Saem em /tmp/shots/N.png
import asyncio
from playwright.async_api import async_playwright
BOT="""([n,keepBalls])=>{const E=__egg;for(let f=0;f<n;f++){
  const its=E.items;if(!keepBalls)for(let i=its.length-1;i>=0;i--)if(its[i].type==='ball'||its[i].type==='rotten')its.splice(i,1);
  const eg=its.filter(i=>(i.type==='egg')&&!(i.wait>0)&&i.state==='fall').sort((a,b)=>b.y-a.y)[0];
  if(eg){E.fox.x=Math.max(0,Math.min(128,eg.x+4-8));}E.keys.m=!!eg&&eg.y>120;
  if(keepBalls){const b=its.find(i=>i.type==='ball'&&i.state==='fall'&&i.y>100);if(b&&Math.abs(b.x+4-(E.fox.x+8))<12){E.fox.x=E.fox.x>64?E.fox.x-30:E.fox.x+30;}}
  E.update();if(E.state!=='play')break;}E.render();return [E.state,E.pts,E.lives,E.roarP(),E.rainT,E.full];}"""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        c=await b.new_context(viewport={'width':402,'height':874},device_scale_factor=3,is_mobile=True,has_touch=True,locale='en-US',
            user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1')
        await c.add_init_script("window.requestAnimationFrame=()=>0;localStorage.setItem('eggsplash-boca','1');localStorage.setItem('eggsplash-visto',JSON.stringify(['dourado','podre','galinha','chao','fome','rugido','bola','pintinho','vinganca','nervoso']));Math.random=(()=>{let s=7;return()=>{s=(s*16807)%2147483647;return (s-1)/2147483646}})();")
        pg=await c.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto('file://'+__import__('os').path.abspath(__import__('os').path.join(__import__('os').path.dirname(__file__),'..','index.html'))+'');await pg.wait_for_timeout(500)
        await pg.evaluate('__egg.render()');await pg.screenshot(path='/tmp/shots/1.png')
        await pg.evaluate('__egg.reset()')
        r=await pg.evaluate(BOT,[60*25,False]);print('after warm',r)
        r=await pg.evaluate(BOT,[60*8,True]);print('play',r);await pg.screenshot(path='/tmp/shots/2.png')
        # rain
        for i in range(40):
            rp=await pg.evaluate('__egg.roarP()')
            if rp>=1:break
            await pg.evaluate(BOT,[120,False])
        await pg.evaluate('__egg.doRoar()');r=await pg.evaluate(BOT,[75,False]);print('rain',r);await pg.screenshot(path='/tmp/shots/3.png')
        r=await pg.evaluate(BOT,[60*12,False]);print('post',r)
        r=await pg.evaluate(BOT,[60*10,True]);print('play2',r);await pg.screenshot(path='/tmp/shots/4.png')
        # hunger: stop eating
        await pg.evaluate('__egg.full=0.05')
        r=await pg.evaluate("""(n)=>{const E=__egg;for(let f=0;f<n;f++){const its=E.items;for(let i=its.length-1;i>=0;i--)if(its[i].type!=='egg'||its[i].y>150)its.splice(i,1);E.keys.m=false;E.update();}E.render();return [E.state,E.full,E.lives]}""",90)
        print('hunger',r);await pg.screenshot(path='/tmp/shots/5.png')
        # game over
        r=await pg.evaluate("""()=>{const E=__egg;E.lives=1;for(let f=0;f<60*30&&E.state==='play';f++){const its=E.items;const b=its.find(i=>i.type==='ball');E.keys.m=false;if(b)E.fox.x=Math.max(0,Math.min(128,b.x+4-8));E.update();}for(let f=0;f<200;f++)E.update();E.render();return [E.state,E.pts]}""")
        print('over',r);await pg.screenshot(path='/tmp/shots/6.png')
        print('errs',errs);await b.close()
asyncio.run(main())
