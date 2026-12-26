"""Fit and evaluate PeekSlip's text-shape model, using synthetic data only.

Requires Python, scikit-learn, and Playwright with Chromium installed.
Run with --write to embed a freshly fitted tree. Without it, the script
evaluates the already-shipped browser detector. No external data is needed.
"""
import argparse
import json
import re
from pathlib import Path
from playwright.sync_api import sync_playwright
from sklearn.tree import DecisionTreeClassifier

FILE = Path(__file__).with_name('index.html')
SYNTHETIC = r"""([test,count])=>{
 let seed=test ? 71229 : 15473;
 const random=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296);
 const pick=a=>a[Math.floor(random()*a.length)];
 const training=['Mia 425','12:33 PM','+1 (555) 0123','Receipt 45','明月山','0123456789','From A to B','1,456.00','0xA1…7C','Hi','• Order 054'];
 const held=['Parcel 17B','04 JAN 2027','西湖路 38 号','Room 38','28.73 USDC','Memo for Kai','5:08','S.J.','例子','pickup-801','visit@example.org'];
 const screens=[];
 const el=document.createElement('canvas');el.width=600;el.height=128;
 const g=el.getContext('2d',{alpha:false,willReadFrequently:true});
 for(let k=0;k<count;k++){
  const label=k%2;
  const fg=pick(['#161a20','#222','#1d3058','#512929','#15644b']),bg=pick(['#fff','#f8f6ff','#ffeed0']);
  const dark=random()<.44;
  g.fillStyle=dark?fg:bg;g.fillRect(0,0,600,128);
  const size=10+Math.floor(random()*71),x=12+Math.floor(random()*20);
  g.fillStyle=dark?bg:fg;g.strokeStyle=g.fillStyle;
  if(label){
   const font=pick(test?['Georgia','Verdana','Courier New']:['Arial','Times New Roman','Consolas']);
   g.font=(random()<.4?'bold ':'')+size+'px "'+font+'",sans-serif';
   g.fillText(pick(test?held:training),x,94,542);
  }else{
   const mode=k/2%6;g.lineWidth=1+Math.floor(random()*4);
   if(mode===0){for(let i=x;i<500;i+=3+Math.floor(random()*10))g.fillRect(i,13,1+Math.floor(random()*4),51)}
   if(mode===1){for(let i=0;i<4;i++)g.fillRect(x+i*87,13,52,48)}
   if(mode===2){g.beginPath();for(let i=0;i<50;i++)g.lineTo(x+i*9,10+random()*58);g.stroke()}
   if(mode===3){for(let i=0;i<4;i++){g.beginPath();g.arc(x+i*77,42,8+random()*10,0,Math.PI*2);g.fill()}}
   if(mode===4){for(let i=0;i<5;i++)g.strokeRect(x+i*89,15,45,34)}
   if(mode===5){for(let i=0;i<110;i++)g.fillRect(x+random()*521,10+random()*51,2+random()*6,2+random()*6)}
  }
  const found=candidates(el);

  const boxes=found.filter(c=>isText(c.features));
  let covered=null;
  if(test && label){
   // Remove suggested pixels, then check what is still different from
   // the solid background. Even a single antialiased pixel counts.
   g.fillStyle=dark?fg:bg;
   for(const c of boxes)g.fillRect(...c.rect);
   const raw=new Uint32Array(g.getImageData(0,0,el.width,el.height).data.buffer);
   covered=raw.every(v=>v===raw[0]);
  }
  screens.push({label,rows:found.map(c=>c.features),hit:boxes.length>0,covered});
 }
 return screens;
}"""

def encode(tree, i=0):
    if tree.children_left[i] < 0:
        return int(tree.value[i][0].argmax())
    return [int(tree.feature[i]), round(float(tree.threshold[i]), 8),
            encode(tree, tree.children_left[i]), encode(tree, tree.children_right[i])]

def main(write):
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(offline=True)
        page.goto(FILE.resolve().as_uri())
        if write:
            train=page.evaluate(SYNTHETIC,[False,2400])
            xy=[(vec,e['label']) for e in train for vec in e['rows']]
            print('training: 2400 strips,',len(xy),'candidate regions')
            clf=DecisionTreeClassifier(max_depth=6,min_samples_leaf=5,random_state=21,class_weight='balanced')
            clf.fit(*zip(*xy))
            model=json.dumps(encode(clf.tree_),separators=(',',':'))
            text,n=re.subn(r'const textTree=.*?;', 'const textTree='+model+';',FILE.read_text(encoding='utf8'))
            assert n==1
            FILE.write_text(text,encoding='utf8')
            page.reload()
        test=page.evaluate(SYNTHETIC,[True,400])
        print('400 held-out synthetic strips, binary presence test')
        for label in [1,0]:
            rows=[e for e in test if e['label']==label]
            print('text' if label else 'decoration',sum(e['hit'] for e in rows),'flagged of',len(rows))
        print('fully covered text strips',sum(1 for e in test if e['covered']),'of 200')
        browser.close()

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--write',action='store_true')
    main(args.parse_args().write)
