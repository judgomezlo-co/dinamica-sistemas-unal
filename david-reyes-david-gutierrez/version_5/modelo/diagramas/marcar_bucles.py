import re,sys
s=open('laid.dot').read()
pos={}
for m in re.finditer(r'\n\t(\w+)\t\[(.*?)\];', s, re.S):
    p=re.search(r'pos="([\d.]+),([\d.]+)"', m.group(2))
    if p and '->' not in m.group(1): pos[m.group(1)]=(float(p.group(1)),float(p.group(2)))
loops={"R1":["K","a","Des","V"],"B1":["a","Gen","D","ED","Des"],"B2":["D","ED","Des","Gen"],
"R2":["Des","P","r","Gen"],"R3":["D","ED","Pago"],"B3":["K","a","Gen","D","I"],"B4":["a","U","r","I","K"]}
off=dict(json:=None) if False else {}
import json
off=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
add=[]
for k,v in loops.items():
    x=sum(pos[n][0] for n in v)/len(v); y=sum(pos[n][1] for n in v)/len(v)
    dx,dy=off.get(k,(0,0)); x+=dx; y+=dy
    col = "#c0392b" if k[0]=="R" else "#1f6f43"
    add.append(f'\tL{k} [label="{k}", shape=circle, width=0.42, height=0.42, fixedsize=true, style=filled, fillcolor="{"#fdecea" if k[0]=="R" else "#e6f4ea"}", color="{col}", fontcolor="{col}", fontsize=13, pos="{x:.0f},{y:.0f}"];')
    print(k, round(x), round(y))
s=s.rstrip().rstrip('}')+"\n"+"\n".join(add)+"\n}\n"
open('final.dot','w').write(s)
