// So no teste dos simuladores (workflow "iOS → simuladores"): entra na copia www/index.html, nunca no app da loja.
// Fica na tela inicial por 12 s, joga sozinho por ~14 s e depois segue parado para o teste de sair e voltar.
(()=>{const E=__egg;let on=false;
setTimeout(()=>{E.reset();on=true;},12000);
setInterval(()=>{if(!on||E.state!=='play')return;
  const its=E.items.filter(i=>i.state==='fall'&&!(i.wait>0)),e=its.filter(i=>i.type==='egg').sort((a,b)=>b.y-a.y)[0];
  const b=its.find(i=>i.type==='ball'&&i.y>90&&Math.abs(i.x-E.fox.x-4)<18);let d=0;
  if(b)d=b.x+4<E.fox.x+8?1:-1;else if(e)d=Math.abs(e.x-4-E.fox.x)<3?0:e.x-4<E.fox.x?-1:1;
  E.keys.l=d<0;E.keys.r=d>0;E.keys.m=!!e&&!b&&e.y>110;},30);
})();
