"""Run from the Blockside root after building Jong. Test a private copy of the page."""
from pathlib import Path
import sys, tempfile, os
sys.path.insert(0,str(Path('src').resolve()))
import admin
probe = """
try {
 const levels=NV.levels, stairs=NV.ladders;
 R.levels=levels.map(l=>[l.deck.id,l.N.cells.length]);
 R.drop=sh.ladDrop.filter(l=>!l.rope).map(l=>l.name);
 R.rope=sh.ladDrop.filter(l=>l.rope).map(l=>l.name);
 R.stairs=stairs.map(l=>l.name);
 const index=id=>levels.findIndex(l=>l.deck.id===id);
 const main=index("main"), bilge=index("bilge"), hold=index("hold");
 const bottom=stairs.find(l=>l.lo===bilge&&l.hi===hold);
 const upper=stairs.find(l=>l.lo===hold&&l.hi===main);
 const n=levels[bilge].N;
 const dest=navSnap(n,[260,120,1],5);
 const hands=sh.crew.filter(c=>c.hand&&c.hand.lv===bilge);
 R.spawn=[hands.length,hands.filter(c=>handReg(sh,c)===bottom.ra).length];
 const c=hands.find(c=>c.role===ROLE.HAND);
 const trip=(lv,target)=>{
   const h=c.hand,N=levels[lv].N;
   const route=handRoute(sh,h.lv,lv,c.pos[0],navPos(N,target)[0],handReg(sh,c),N.reg[target]);
   if(!route) throw Error('no route');
   h.legs=route.concat([{w:lv,to:target}]);
   let crossed=[],i=0;
   for(;i<6000 && (h.legs.length||h.wp||h.climb);i++){
     sh.navN=1; SIMT+=1/30;
     const prev=h.lv;
     stepHand(sh,c,1/30);
     if(h.lv!==prev) crossed.push(levels[h.lv].deck.id);
   }
   return [crossed,c.pos.slice(),h.lv===lv && navSnap(N,c.pos,2)===target,i];
 };
 R.start=trip(main,upper.ib);
 R.down=trip(bilge,dest);
 R.up=trip(main,upper.ib);
 bottom.broken=true;
 R.blocked=handRoute(sh,main,bilge,230,260)===null && handRoute(sh,bilge,main,260,230)===null;
} catch(err){ R.fail=String(err); }
done();return;
"""
page=Path('index.html').read_text(encoding='utf8')
needle='R.binds = ropeBindsFresh(sh);'
assert page.count(needle)==1
with tempfile.NamedTemporaryFile(dir='.',suffix='.html',delete=False) as temp:
    temp.write(page.replace(needle,probe).encode())
try:
    r=admin.shipcheck_page(next(c for c in admin.CHROMES if os.path.exists(c)),'jong',prod=temp.name)
finally:
    Path(temp.name).unlink()
print(r)
assert r and not r.get('fail') and len(r['stairs'])==3 and not r['drop'] and r['blocked']
assert r['down'][0]==['hold','bilge'] and r['up'][0]==['hold','main']
assert r['spawn'][0]>0 and r['spawn'][0]==r['spawn'][1] and r['start'][2]
assert r['down'][2] and r['up'][2]
