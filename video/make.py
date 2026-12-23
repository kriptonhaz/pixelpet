"""Writes index.html: scenes, bands and the timeline of the video."""
from pathlib import Path
SCENES=[('title',0,6),('care',6,8),('games',14,6),('battle',20,18),('evolve',38,8),('pets',46,8),('wild',54,8),('days',62,8),('link',70,10),('nav',80,8),('end',88,6)]
vid=0
def video(name,start,dur,src=0):
    global vid; vid+=1
    return f'<video id="v{vid}" class="clip" src="media/{name}.mp4" muted playsinline preload="auto" data-start="{start}" data-duration="{dur}" data-media-start="{src}" data-track-index="{2+vid%4}"></video>'
def band(id,clips,small=True): return f'<div class="band {"small" if small else "large"}" id="{id}"><i class="strap up"></i><i class="strap down"></i><div class="case"><div class="screen">{"".join(clips)}</div></div></div>'
def img(n,cls='',id=''): return f'<img src="media/{n}.png" alt=""{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}{f" id={chr(34)}{id}{chr(34)}" if id else ""}>'
def step(id,h,p): return f'<div class="step" id="{id}"><h2>{h}</h2><p>{p}</p></div>'
S={}
S['title']='<div class="hero"><h1 id="logo">PixelPet</h1><p id="tagline">A virtual pet that lives on your Xiaomi Smart Band 7</p></div><div class="parade">'+''.join(img(f'p{i}','hop') for i in (0,14,33,42,69))+'</div>'
S['care']='<div class="col left">'+step('c1','Hatch it','Tap the egg to warm it.')+step('c2','Feed it','Each one has its tastes.')+step('c3','Heal it','Pick the right medicine.')+'</div><div class="trio right">'+band('b1',[video('hatch',6,8)])+band('b2',[video('feed',7.6,6.4)])+band('b3',[video('meds',9.2,4.8)])+'</div>'
S['games']='<div class="trio leftside">'+band('g1',[video('fly',14,6)])+band('g2',[video('jump',14,6)])+band('g3',[video('catch',14,6)])+'</div><div class="col rightside">'+step('gt','Three mini games','Fly, Jump and Catch. Your own pet is the player.')+'</div>'
S['battle']='<div class="stage">'+band('bb',[video('battle',20,7,2),video('battle',27,5.5,10.5),video('battle',32.5,5.5,22.2)],False)+'</div><div class="talk">'+step('t1','Take a walk','The band counts your real steps.')+step('t2','A monster!','Fight it, or run. Lose, and your pet is gone for good.')+step('t3','Pick your move','Leaf beats water. Know your elements.')+step('t4','Win and level up','New skills, new eggs, a fuller album.')+'</div><div class="duel">'+img('p1','','me')+img('m33','','foe')+'</div>'
S['evolve']='<div class="stage mid">'+band('be',[video('evolve',38,8,1.1)],False)+'</div><div class="evo-text">'+step('e1','It evolves','How you raise it decides what it becomes.')+'</div><div class="branch"><p id="eb">One Sprout, eight adult forms</p><div class="forms">'+''.join(img(f'p{i}','form') for i in (2,3,4,5,6,7,8,72))+'</div></div>'
S['pets']='<div class="bar"><h2 id="ph">8 species, 80 forms</h2><p id="pp">From common Sprouts to a legendary Dragon</p></div><div class="wall">'+''.join(img(f'p{i}','pet') for i in range(80))+'</div>'
M=[(b,e) for b in range(8) for e in range(8)]; rows=[M[0:22],M[22:43],M[43:64]]
S['wild']='<div class="bar"><h2 id="wh">64 wild monsters</h2><p id="wp">Eight elements, five rarities and a weekly boss</p></div>'+''.join(f'<div class="lane" id="l{i}">'+''.join(img(f'm{b}{e}') for b,e in r)+'</div>' for i,r in enumerate(rows))
S['days']='<div class="three">'+''.join(f'<div class="day">{band(i,[video(v,s,round(70-s,2))])}<div class="tag" id="{i}t"><h3>{h}</h3><p>{p}</p></div></div>' for i,v,s,h,p in (('d1','forecast',62,'Real weather','Rain outside is rain inside'),('d2','night',62,'Night pets','Hatch an egg after dark'),('d3','quests',62.6,'Daily quests','All three may win an egg')))+'</div>'
PHONE='<div class="phone" id="handset"><div class="glass">'+video('phone-sync',70,5.4)+video('phone-dex',75.4,4.6)+'</div></div>'
S['link']='<div class="linktext">'+step('k1','PixelPet Link','Feed it on the band, see it on your phone. Live.')+step('k2','The Pixiary','Every monster and pet you have met.')+'</div>'+PHONE+'<div class="trio right">'+band('bl',[video('sync',70,10,.1)])+'</div>'
S['nav']='<div class="stage navband">'+band('bn',[video('nav',80,8)],False)+'</div><div class="navtext">'+step('n1','Finds the way','Google Maps turns, on the band.')+'<div class="needs" id="n2"><h3>Needs the phone app</h3><p><b>PixelPet Link</b> for Android sends the directions. The game itself works without it.</p></div></div>'
S['end']='<div class="hero"><h1 id="logo2">PixelPet</h1><p id="url">github.com/kriptonhaz/pixelpet</p></div><div class="parade">'+''.join(img(f'p{i}','hop2') for i in (72,8,35,50,75))+'</div><p class="small-print" id="fine">Unofficial hobby project, not affiliated with Xiaomi</p>'
CSS=''':root{--ink:#2b2b4a;--paper:#faf8e4;--gold:#ffd040;--red:#d8344a}
@font-face{font-family:"Pixelify Sans";src:url(fonts/PixelifySans.ttf);font-weight:400 700}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1920px;height:1080px;overflow:hidden;background:#6ab4f6}
#root{position:relative;width:100%;height:100%;overflow:hidden;font-family:"Pixelify Sans";color:var(--ink)}
img{display:block;image-rendering:pixelated}
#world,#cloud1,#cloud2,#cloud3{position:absolute}#world{inset:0;width:1920px;height:1080px}#cloud1{left:120px;top:70px}#cloud2{left:1180px;top:150px}#cloud3{left:700px;top:300px;width:304px}
#shade{position:absolute;inset:0;background:#1c1f4a;opacity:0}
.scene{position:absolute;inset:0;opacity:0;visibility:hidden}
#s-title{opacity:1;visibility:visible}
h1{font-size:300px;line-height:.95;font-weight:700;color:var(--paper);text-shadow:0 12px 0 var(--ink),12px 0 0 var(--ink),-12px 0 0 var(--ink),0 -12px 0 var(--ink),9px 9px 0 var(--ink),-9px 9px 0 var(--ink),9px -9px 0 var(--ink),-9px -9px 0 var(--ink),0 26px 0 var(--ink)}
h2{font-size:92px;line-height:1;font-weight:700}h3{font-size:46px;line-height:1.05;font-weight:700}p{font-size:42px;line-height:1.2;font-weight:500}
.hero{position:absolute;left:0;right:0;top:120px;display:flex;flex-direction:column;align-items:center;gap:56px}
.hero p,.step,.needs,.bar,.tag{background:var(--paper);border:8px solid var(--ink);box-shadow:0 10px 0 var(--ink)}
.hero p{font-size:52px;padding:18px 40px}
.parade{position:absolute;left:150px;right:150px;bottom:64px;display:flex;justify-content:space-between;align-items:flex-end}.parade img{width:288px;height:288px}
.step{padding:30px 40px 34px;display:flex;flex-direction:column;gap:14px}
.band{position:relative}.small{width:334px;height:783px}.large{width:432px;height:1028px}
.case{position:absolute;inset:0;background:#1b1c28;border:6px solid #44485e;overflow:hidden}.small .case{border-radius:167px;padding:18px 17px}.large .case{border-radius:216px;padding:18px}
.screen{position:relative;width:100%;height:100%;overflow:hidden;background:#000}.small .screen{border-radius:144px}.large .screen{border-radius:192px}
.screen video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.strap{position:absolute;left:12%;right:12%;height:400px;background:#30334a;border:6px solid #232537}.up{bottom:88%}.down{top:88%}
.col{position:absolute;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center;gap:44px}
.left{left:90px;width:640px}.trio{position:absolute;top:0;bottom:0;display:flex;align-items:center;gap:26px}.right{right:70px}.leftside{left:70px}.rightside{right:90px;width:660px}
.stage{position:absolute;left:210px;top:26px}
.talk{position:absolute;left:800px;top:110px;width:960px;height:330px}.talk .step{position:absolute;left:0;top:0;width:100%}
.duel{position:absolute;left:800px;right:130px;bottom:70px;height:384px;display:flex;justify-content:space-between}.duel img{width:384px;height:384px}
.mid{left:210px}.evo-text{position:absolute;left:800px;top:90px;width:960px}
.branch{position:absolute;left:800px;width:960px;top:400px;display:flex;flex-direction:column;gap:22px}.branch p{font-size:46px;font-weight:700;color:var(--ink)}.forms{display:grid;grid-template-columns:repeat(4,1fr);gap:16px 0}.forms img{width:224px;height:224px}
.bar{position:absolute;left:90px;top:56px;padding:26px 44px 30px;display:flex;flex-direction:column;gap:10px}
.wall{position:absolute;left:64px;right:64px;top:330px;display:grid;grid-template-columns:repeat(16,112px);gap:28px 0}.wall img{width:112px;height:112px}
.lane{position:absolute;left:0;display:flex;gap:16px}.lane img{width:192px;height:192px}#l0{top:320px}#l1{top:560px}#l2{top:800px}
.three{position:absolute;inset:0;display:flex;justify-content:center;gap:120px;padding-top:36px}.day{width:500px;display:flex;flex-direction:column;align-items:center;gap:26px}.tag{width:500px;padding:18px 24px 22px;text-align:center}.tag p{font-size:34px}
.navband{left:auto;right:260px}.navtext{position:absolute;left:110px;top:150px;width:960px;display:flex;flex-direction:column;gap:60px}.needs{background:var(--gold);padding:34px 42px 38px;display:flex;flex-direction:column;gap:14px}.needs h3{font-size:58px}
.linktext{position:absolute;left:90px;top:330px;width:700px}.linktext .step{position:absolute;left:0;top:0;width:100%}
.phone{position:absolute;left:890px;top:34px;width:486px;height:1012px;background:#1b1c28;border:6px solid #44485e;border-radius:64px;padding:12px}.glass{position:relative;width:100%;height:100%;overflow:hidden;border-radius:46px;background:#0f1230}.glass video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.small-print{position:absolute;left:0;right:0;bottom:14px;text-align:center;font-size:30px;color:#17331a;font-weight:600}
#s-end .parade{bottom:84px}
#wipe{position:absolute;inset:0;display:flex;flex-direction:column;pointer-events:none}#wipe b{display:block;width:1920px;height:135px;background:var(--ink)}'''
JS='''const tl=gsap.timeline({paused:true}),$=(s)=>gsap.utils.toArray(s);
const scenes=%s;
// striped wipe on each cut, as in the game
$("#wipe b").forEach((b,i)=>{const odd=i%%2;tl.set(b,{scaleX:0,transformOrigin:odd?"0%% 50%%":"100%% 50%%"},0);
  scenes.slice(1).forEach(([,t])=>{tl.set(b,{transformOrigin:odd?"0%% 50%%":"100%% 50%%"},t-.3);tl.to(b,{scaleX:1,duration:.26,ease:"power2.in"},t-.29);tl.set(b,{transformOrigin:odd?"100%% 50%%":"0%% 50%%"},t+.02);tl.to(b,{scaleX:0,duration:.3,ease:"power2.out"},t+.03);});});
scenes.forEach(([n,t,d],i)=>{if(i)tl.set("#s-"+n,{autoAlpha:1},t);if(i<scenes.length-1)tl.set("#s-"+n,{autoAlpha:0},t+d);});
tl.fromTo("#cloud1",{x:-60},{x:420,duration:94,ease:"none"},0).fromTo("#cloud2",{x:0},{x:-560,duration:94,ease:"none"},0).fromTo("#cloud3",{x:-200},{x:260,duration:94,ease:"none"},0);
const pop=(s,t,o={})=>tl.fromTo(s,{scale:0,opacity:0},{scale:1,opacity:1,duration:.45,ease:"back.out(1.7)",...o},t);
const slide=(s,t,x,y=0,o={})=>tl.fromTo(s,{x,y,opacity:0},{x:0,y:0,opacity:1,duration:.55,ease:"power3.out",...o},t);
const rise=(s,t,o={})=>tl.fromTo(s,{y:1150},{y:0,duration:.75,ease:"back.out(1.1)",...o},t);
const hops=(s,t,n,h=46)=>$(s).forEach((e,i)=>{for(let k=0;k<n;k++){const a=t+k*1+(i%%2)*.5;tl.to(e,{y:-h,duration:.2,ease:"power2.out"},a);tl.to(e,{y:0,duration:.22,ease:"power2.in"},a+.2);}});
// title
tl.fromTo("#logo",{y:-460},{y:0,duration:.9,ease:"bounce.out"},.15);pop("#tagline",1.1);
$(".hop").forEach((e,i)=>tl.fromTo(e,{y:480},{y:0,duration:.5,ease:"back.out(1.5)"},1.5+i*.14));hops(".hop",3,3);
// care
[["#c1","#b1",6.05],["#c2","#b2",7.6],["#c3","#b3",9.2]].forEach(([c,b,t])=>{slide(c,t+.1,-720);rise(b,t);});
// games
["#g1","#g2","#g3"].forEach((b,i)=>rise(b,14.05+i*.14));pop("#gt",14.7);
// battle
rise("#bb",20.05);slide("#t1",20.4,900);
[["#t1","#t2",23],["#t2","#t3",28.1],["#t3","#t4",34.2]].forEach(([a,b,t])=>{tl.to(a,{x:1150,opacity:0,duration:.3,ease:"power2.in"},t-.3);slide(b,t,0,-420,{ease:"back.out(1.3)"});});
slide("#me",20.7,-300,0);[21.3,21.8,22.3].forEach((t)=>{tl.to("#me",{y:-34,duration:.16,ease:"power2.out"},t);tl.to("#me",{y:0,duration:.18,ease:"power2.in"},t+.16);});
slide("#foe",22.9,700,0,{duration:.7});
[29.9].forEach((t)=>{tl.to("#me",{x:300,duration:.16,ease:"power3.in"},t);tl.to("#me",{x:0,duration:.4,ease:"power2.out"},t+.18);[0,1,2,3].forEach((k)=>{tl.to("#foe",{x:k%%2?-16:22,opacity:k%%2?1:.35,duration:.07},t+.17+k*.08);});tl.to("#foe",{x:0,opacity:1,duration:.1},t+.5);});
tl.to("#foe",{y:460,opacity:0,duration:.5,ease:"power2.in"},33.4);[34.4,35.2,36,36.8].forEach((t)=>{tl.to("#me",{y:-70,duration:.2,ease:"power2.out"},t);tl.to("#me",{y:0,duration:.22,ease:"power2.in"},t+.2);});
// evolve
tl.to("#shade",{opacity:.55,duration:.01},38).to("#shade",{opacity:.75,duration:4.6,ease:"power1.in"},38.1).to("#shade",{opacity:0,duration:.25},43);
tl.fromTo("#be",{scale:.92},{scale:1,duration:4.9,ease:"none"},38);tl.fromTo("#be",{rotation:-1.2},{rotation:1.2,duration:.12,repeat:9,yoyo:true,ease:"none"},41.8);tl.to("#be",{rotation:0,duration:.1},43);
slide("#e1",38.5,900);tl.fromTo("#eb",{opacity:0},{opacity:1,duration:.3},43);$(".form").forEach((e,i)=>pop(e,43.1+i*.1));
// pets: the wall fills from left to right
slide("#s-pets .bar",46.2,-900);$(".pet").forEach((e,i)=>pop(e,46.5+(i%%16)*.09+Math.floor(i/16)*.16,{duration:.35}));
$(".pet").forEach((e,i)=>{[50,51,52].forEach((t)=>{const a=t+(i%%16)*.045;tl.to(e,{y:-16,duration:.12,ease:"power2.out"},a);tl.to(e,{y:0,duration:.14,ease:"power2.in"},a+.12);});});
// monsters: three lanes against each other
slide("#s-wild .bar",54.2,0,-320);tl.fromTo("#l0",{x:120},{x:-2700,duration:8,ease:"none"},54).fromTo("#l1",{x:-2580},{x:180,duration:8,ease:"none"},54).fromTo("#l2",{x:60},{x:-2560,duration:8,ease:"none"},54);
// days
[["#d1",62.05],["#d2",62.35],["#d3",62.65]].forEach(([b,t])=>{rise(b,t);pop(b+"t",t+.5);});tl.to("#shade",{opacity:.0,duration:.1},69);
// phone and band together, then the album
slide("#k1",70.3,-900);rise("#handset",70.05);rise("#bl",70.2);tl.to("#k1",{x:-900,opacity:0,duration:.3,ease:"power2.in"},75.1);slide("#k2",75.4,0,-420,{ease:"back.out(1.3)"});
// nav
slide("#n1",80.3,-1000);rise("#bn",80.05);pop("#n2",82.2);
// end
tl.fromTo("#logo2",{y:-460},{y:0,duration:.9,ease:"bounce.out"},88.15);pop("#url",89);$(".hop2").forEach((e,i)=>tl.fromTo(e,{y:520},{y:0,duration:.5,ease:"back.out(1.5)"},89.2+i*.12));hops(".hop2",90.4,2,40);tl.fromTo("#fine",{opacity:0},{opacity:1,duration:.4},90);
window.__timelines["main"]=tl;'''%str([list(s) for s in SCENES]).replace("'",'"')
html=f'''<!doctype html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=1920, height=1080" />
<title>PixelPet</title>
<script src="https://cdn.jsdelivr.net/npm/gsap@3.14.2/dist/gsap.min.js"></script>
<style>
{CSS}
</style>
</head>
<body>
<div id="root" data-composition-id="main" data-start="0" data-duration="94" data-width="1920" data-height="1080">
{img('world',id='world')}{img('cloud',id='cloud1')}{img('cloud',id='cloud2')}{img('cloud',id='cloud3')}<div id="shade"></div>
'''+'\n'.join(f'<div class="scene" id="s-{n}">{S[n]}</div>' for n,_,_ in SCENES)+f'''
<div id="wipe">{'<b></b>'*8}</div>
<audio id="tune" class="clip" src="media/tune.wav" data-start="0" data-duration="94" data-track-index="1" data-volume="0.8"></audio>
</div>
<script>
{JS}
</script>
</body>
</html>
'''
(Path(__file__).parent/'index.html').write_text(html)
