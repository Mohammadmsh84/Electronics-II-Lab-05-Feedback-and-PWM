from pathlib import Path
import re,json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'Verification'/'schematic_previews';OUT.mkdir(exist_ok=True)

def check(path):
    lines=path.read_text().splitlines();wires=[];flags=[];els=[];cur=None
    for l in lines:
        p=l.split()
        if not p:continue
        if p[0]=='WIRE':wires.append(((int(p[1]),int(p[2])),(int(p[3]),int(p[4]))))
        if p[0]=='FLAG':flags.append(((int(p[1]),int(p[2])),p[3]))
        if p[0]=='SYMBOL':
            cur={'kind':p[1],'x':int(p[2]),'y':int(p[3])};els.append(cur)
        if p[:2]==['SYMATTR','InstName']:cur['name']=p[2]
        if p[:2]==['SYMATTR','Value']:cur['value']=' '.join(p[2:])
    points={p for w in wires for p in w}|{p for p,n in flags}
    for e in els:
        sy=(path.parent/(e['kind']+'.asy')).read_text().splitlines();pins=[];prefix=''
        for l in sy:
            p=l.split()
            if p[:2]==['SYMATTR','Prefix']:prefix=p[2]
            if p and p[0]=='PIN':pins.append((e['x']+int(p[1]),e['y']+int(p[2])))
        e['pins']=pins;e['prefix']=prefix;e['symbol_lines']=sy;points.update(pins)
    parent={p:p for p in points}
    def find(p):
        while parent[p]!=p:parent[p]=parent[parent[p]];p=parent[p]
        return p
    def union(a,b):parent[find(a)]=find(b)
    for a,b in wires:
        assert a[0]==b[0] or a[1]==b[1]
        for p in points:
            if min(a[0],b[0])<=p[0]<=max(a[0],b[0]) and min(a[1],b[1])<=p[1]<=max(a[1],b[1]):union(a,p)
    byname={}
    for p,n in flags:
        n=n.upper()
        if n in byname:union(p,byname[n])
        byname[n]=p
    labels={}
    for p,n in flags:
        k=find(p);n=n.upper()
        assert k not in labels or labels[k]==n, f'{path.name}: short between {labels.get(k)} and {n}'
        labels[k]=n
    net={}
    for e in els:
        name=e['name']
        if e['prefix']=='X' and not name.upper().startswith('X'):name='X'+name
        nodes=[labels.get(find(p)) for p in e['pins']]
        assert None not in nodes, f'{path}: floating/unlabelled node at {name}: {nodes}'
        net[name.upper()]=(nodes,e['value'])
    if path.name.startswith('01_'):ref=path.parent/'01_bias.cir'
    elif path.name.startswith('03_'):ref=path.with_name(path.stem+'_AC.cir')
    else:ref=path.with_suffix('.cir')
    expected={}
    for l in ref.read_text().splitlines()[1:]:
        if not l or l.startswith(('*','.','+')):continue
        p=l.split();n=5 if p[0][0].upper()=='X' else 3 if p[0][0].upper()=='Q' else 2
        expected[p[0].upper()]=([x.upper() for x in p[1:n+1]],' '.join(p[n+1:]))
    assert net==expected, f'{path.name}: {net}\n!=\n{expected}'
    # Visual inspection render of the *same* ASC and ASY coordinates.
    fig,ax=plt.subplots(figsize=(13.5,7.5));ax.set_aspect('equal');ax.axis('off')
    for a,b in wires:ax.plot([a[0],b[0]],[-a[1],-b[1]],color='#2364a0',lw=1)
    for p,n in flags:
        x,y=p
        if n=='0':
            for j,w in enumerate([16,10,4]):ax.plot([x-w,x+w],[-y-j*5,-y-j*5],color='#2364a0',lw=1)
        else:ax.text(x,y*-1+9,n,fontsize=8,color='#2364a0',va='bottom',ha='left')
    for e in els:
        x,y=e['x'],e['y']
        for l in e['symbol_lines']:
            p=l.split()
            if p and p[0]=='LINE':
                x1,y1,x2,y2=map(int,p[2:6]);ax.plot([x+x1,x+x2],[-y-y1,-y-y2],color='#172d3d',lw=1)
            if p and p[0]=='CIRCLE':
                x1,y1,x2,y2=map(int,p[2:6]);ax.add_patch(Circle((x+(x1+x2)/2,-y-(y1+y2)/2),(x2-x1)/2,fill=False,color='#172d3d',lw=1))
        if e['kind'] in ('LabRH','LabCH'):tx,ty=x+48,-y+27;ha='center'
        elif e['kind']=='LabNPN':tx,ty=x+96,-y-50;ha='left'
        elif e['kind']=='LabOP':tx,ty=x+68,-y-22;ha='left'
        else:tx,ty=x+27,-y-35;ha='left'
        val=e['value'];val=val if len(val)<22 else val[:22]+'...'
        ax.text(tx,ty,e['name']+'\n'+val,fontsize=8,va='center',ha=ha)
    for l in lines:
        if l.startswith('TEXT ') and ' ;' in l:
            p=l.split(maxsplit=6);x=int(p[1]);y=int(p[2]);txt=p[-1].lstrip(';');ax.text(x,-y,txt,fontsize=10,color='#172d3d',weight='bold')
    ax.margins(.06);fig.tight_layout();fig.savefig(OUT/(path.stem+'.png'),dpi=140);plt.close(fig)
    return {'file':str(path.relative_to(ROOT)),'components':len(els),'reference_netlist':ref.name,'connectivity':'PASS'}

results=[check(p) for p in sorted((ROOT/'alternate').rglob('*.asc'))]
(ROOT/'Verification'/'schematic_connectivity.json').write_text(json.dumps(results,indent=2))
print(json.dumps(results,indent=2))
