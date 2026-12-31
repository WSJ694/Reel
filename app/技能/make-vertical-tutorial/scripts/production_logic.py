"""工作台记录的库名和可见帧去重。"""
IDEA,FX,MF,SRC='Koda灵感库','Koda效果与转场库','MotionFace','E盘源码库'
GROUPS={IDEA:'Koda 灵感',FX:'效果与转场',MF:MF,SRC:'E 盘源码'}

def intervals(ranges):
    out=[]
    for a,b in sorted(ranges):
        if out and a<=out[-1][1]:out[-1][1]=max(out[-1][1],b)
        else:out.append([a,b])
    return out

def ratio(rows):
    def count(rs):return sum(b-a for a,b in intervals(rs))
    total=count((r['起帧'],r['止帧']) for r in rows)
    mine=count((r['起帧'],r['止帧']) for r in rows if r['类别']=='自编动画')
    return total,mine

