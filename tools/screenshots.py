# Prints da loja com frase em cima: python3 tools/screenshots.py  (Playwright + Pillow). Saem em store/screenshots/<idioma>/N.png
#   6,3" (obrigatorio): 1206x2622. CENAS=0,3 refaz so essas. Com DUO=1 saem tambem 2007x2853 (Duo aberto) em <idioma>-duo/.
# As cenas sao o proprio jogo rodando com semente fixa e um bot; so a frase e a moldura sao da montagem.
import asyncio,os,re,sys,base64,io
from playwright.async_api import async_playwright
from PIL import Image
RAIZ=os.path.abspath(os.path.join(os.path.dirname(__file__),'..'));EXE=os.environ.get('CHROME')
FONTE=re.search(r"@font-face\{font-family:Silkscreen;.*?\}",open(RAIZ+'/index.html').read(),re.S).group(0)
FRASES={'en-US':['EAT THE EGGS.\nDODGE THE BALLS!','ROAR FOR AN\nEGG RAIN!','GOLDEN EGG?\nGIANT FOX!','STAY FED OR\nLOSE A HEART!','2X SPEED,\nDOUBLE POINTS!','BUILD YOUR\nEGG PYRAMID!'],
 'pt-BR':['COMA OS OVOS.\nFUJA DAS BOLAS!','SOLTE O GRITO:\nCHUVA DE OVOS!','OVO DOURADO?\nRAPOSA GIGANTE!','COM FOME, PERDE\nCORAÇÃO!','VELOCIDADE 2X,\nPONTOS EM DOBRO!','MONTE SUA\nPIRÂMIDE!']}
CORES=['#e8792b','#7a4fc0','#c98a12','#b83a2c','#2f6fa8','#3f8a52']
INIT="""window.requestAnimationFrame=()=>0;localStorage.setItem('eggsplash-boca','1');
localStorage.setItem('eggsplash-visto',JSON.stringify(['dourado','podre','galinha','chao','fome','rugido','bola','pintinho','vinganca','nervoso']));
Math.random=(()=>{let s=SEED;return()=>{s=(s*16807)%2147483647;return (s-1)/2147483646}})();"""
# bot: come tudo, foge das bolas de verdade (sem apagar nada da tela). Para quando ok(E) for verdade.
BOT="""([max,ok])=>{const E=__egg,f=eval(ok);for(let n=0;n<max&&E.state==='play';n++){
 const its=E.items.filter(i=>i.state==='fall'&&!(i.wait>0)),fx=E.fox.x+8;
 const e=its.filter(i=>i.type==='egg').sort((a,b)=>b.y-a.y)[0],b=its.find(i=>i.type!=='egg'&&i.type!=='heart'&&i.y>70&&Math.abs(i.x+4-fx)<20);let d=0;
 if(b){if(b._s==null)b._s=b.x<26?1:b.x>112?-1:(fx>=b.x+4?1:-1);d=b._s;}else if(e)d=Math.abs(e.x+4-fx)<2?0:e.x+4<fx?-1:1;
 E.keys.l=d<0;E.keys.r=d>0;E.keys.m=!b&&!!e&&e.y>108&&Math.abs(e.x+4-fx)<12;E.update();if(f(E)){E.render();return true}}E.render();return false}"""
VIS="(E)=>E.items.filter(i=>i.state==='fall'&&!(i.wait>0))"
async def cena(pg,k):
  e=pg.evaluate
  await e('__egg.reset()')
  if k==0: # ovo na boca, bola no ar, 3+ galinhas, de dia
    return await e(BOT,[60*200,f"(E)=>{{const v=({VIS})(E),o=v.find(i=>i.type==='egg'),b=v.find(i=>i.type==='ball');return (E._t=(E._t||0)+1)<60*52&&E.lvl>=2&&E.puddles.length<2&&E.rainT===0&&o&&b&&E.fox.mouth&&o.y>106&&o.y<140&&Math.abs(o.x+4-E.fox.x-8)<9&&b.y>30&&b.y<168&&Math.abs(b.x-o.x)>14&&E.lvlT===0}}"])
  if k==1:
    a=await e(BOT,[60*120,"(E)=>E.lvl>=3&&E.roarP()>=1&&E.lives>=3"]);await e('__egg.doRoar()')
    return a and await e(BOT,[400,"(E)=>E.rainT>0&&E.rainT<420-96&&E.fox.mouth&&E.items.filter(i=>i.rain).length>=9&&!E.fox.roar"])
  if k==2:
    a=await e(BOT,[60*200,"(E)=>E.lvl>=3&&E.score>=25&&E.rainT===0&&E.lives>=4&&!E.bird"]);await e('__egg.dropGold(__egg.fox.x+4,100)')
    return a and await e(BOT,[700,f"(E)=>{{const v=({VIS})(E);return E.fox.big>120&&E.fox.big<430&&E.fox.big%8===0&&v.some(i=>i.type==='ball'&&i.y>60&&i.y<115)&&v.some(i=>i.type==='egg'&&i.y>40)&&!E.bird}}"])
  if k==3:
    a=await e(BOT,[60*100,"(E)=>E.lvl>=2&&E.rainT===0&&E.score>=14&&!E.bird"]);await e('__egg.full=0.02;__egg.lives=3')
    return a and await e("""()=>{const E=__egg;for(let i=0;i<900&&E.state==='play';i++){const v=E.items.filter(i=>i.state==='fall'&&!(i.wait>0)),fx=E.fox.x+8,b=v.find(i=>i.type!=='egg'&&i.y>90&&Math.abs(i.x+4-fx)<18);
      E.keys.m=false;E.keys.l=b&&b.x+4>=fx;E.keys.r=b&&b.x+4<fx;E.update();if(E.weakT>150&&E.weakT<340&&E.frame%30<12&&E.frame%24<12&&v.some(i=>i.type==='egg'&&i.y>60&&i.y<110)){E.render();return true}}E.render();return false}""")
  if k==4: # noite, 2X ligado, combo alto
    await pg.dispatch_event('#spd','pointerdown')
    return await e(BOT,[60*400,f"(E)=>{{const v=({VIS})(E);return E.playNight&&E.lvl>=4&&E.combo>=12&&E.rainT===0&&E.lvlT===0&&!E.bellyOn&&v.length>=2&&v.some(i=>i.type==='ball'&&i.y>45)&&v.some(i=>i.type==='egg'&&i.y>45)}}".replace('E.playNight','(E._t=(E._t||0)+1)>60*92&&E._t<60*114')])
  if k==5:
    await e(BOT,[60*300,"(E)=>{if(E.roarP()>=1)E.doRoar();return E.eaten.length>=140}"]);n=await e('__egg.eaten.length')
    if n<60:return False
    await e('__egg.openPyr()');return True
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(**({'executable_path':EXE} if EXE else {}))
    alvo=[('',402,874,1206,2622,990,62,34)]+([('-duo',669,951,2007,2853,1640,59,34)] if os.environ.get('DUO') else [])
    for lg in FRASES:
      for suf,vw,vh,PW,PH,gw,top,bot in alvo:
        out=f'{RAIZ}/store/screenshots/{lg}{suf}';os.makedirs(out,exist_ok=True)
        for k in (map(int,os.environ['CENAS'].split(',')) if os.environ.get('CENAS') else range(6)):
          ok=False
          for seed in range(7,60):
            c=await b.new_context(viewport={'width':vw,'height':vh},device_scale_factor=gw/vw,is_mobile=True,has_touch=True,locale=lg)
            await c.add_init_script(INIT.replace('SEED',str(seed*997+k)));pg=await c.new_page()
            cd=await c.new_cdp_session(pg);await cd.send('Emulation.setSafeAreaInsetsOverride',{'insets':dict(top=top,bottom=bot,left=0,right=0)})
            await pg.goto('file://'+RAIZ+'/index.html');await pg.wait_for_timeout(180)
            if await cena(pg,k):
              await pg.wait_for_timeout(150);img=await pg.screenshot();ok=True;st=await pg.evaluate('[__egg.pts,__egg.lvl,__egg.lives]');await c.close();break
            await c.close()
          if not ok: print('SEM CENA',lg,k+1);continue
          gh=round(gw*vh/vw);y=PH-gh-round(PW*.03);fs=round(PW/ (15.2 if suf else 13.2));r=round(gw*.115)
          h=f"""<style>{FONTE}*{{margin:0}}body{{width:{PW}px;height:{PH}px;background:{CORES[k]};position:relative;overflow:hidden;font-family:Silkscreen}}
          .t{{position:absolute;left:0;right:0;top:0;height:{y}px;display:flex;align-items:center;justify-content:center;text-align:center;white-space:pre;color:#fff;font-size:{fs}px;line-height:1.22;text-shadow:{fs//14}px {fs//14}px 0 #1b1b1f}}
          .g{{position:absolute;left:{(PW-gw)//2-14}px;top:{y-14}px;border:14px solid #1b1b1f;border-radius:{r}px;overflow:hidden;width:{gw}px;height:{gh}px;box-shadow:14px 14px 0 rgba(0,0,0,.22)}}
          .g img{{display:block;width:{gw}px;height:{gh}px;image-rendering:pixelated}}</style><div class=t>{FRASES[lg][k]}</div><div class=g><img src="data:image/png;base64,{base64.b64encode(img).decode()}"></div>"""
          m=await b.new_page(viewport={'width':PW,'height':PH});await m.set_content(h);await m.wait_for_timeout(250)
          s=await m.screenshot();await m.close();Image.open(io.BytesIO(s)).convert('RGB').save(f'{out}/{k+1}.png')
          print(lg+suf,k+1,'semente',seed,'pts/nivel/vidas',st)
    await b.close()
asyncio.run(main())
