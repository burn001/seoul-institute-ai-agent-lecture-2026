import pandas as pd, numpy as np
D="data/"
YEARS=[2002,2007,2012,2017,2022]
NATIVE='구역 내 거주'; PUB='국공유지·공공기관'
rows={k:{} for k in ['1 물건 기준','2 인원 기준','3 필지 기준','4 면적 기준','5 물건 기준(국공유 제외)']}
chk=[]
for y in YEARS:
    d=pd.read_csv(f"{D}한남3_소유자_스냅샷_{y}-01.csv",encoding='utf-8-sig',dtype=str)
    for c in ['대지권비율','소유지분_퍼센트','보유대지면적_㎡']:
        d[c]=pd.to_numeric(d[c],errors='coerce')
    g=d['소유자_거주지그룹']; nat=(g==NATIVE); pub=(g==PUB)
    # 1 물건
    ps=d.groupby('물건ID')['소유지분_퍼센트'].transform('sum')
    w=d['소유지분_퍼센트']/ps
    w=w.fillna(0)
    a=(w*nat).sum(); tot=w.sum()
    rows['1 물건 기준'][y]=a/tot*100
    rows['5 물건 기준(국공유 제외)'][y]=a/(tot-(w*pub).sum())*100
    # 2 인원
    rep=(d.assign(_a=d['보유대지면적_㎡'].fillna(-1)).sort_values(['소유자_인물ID','_a'],ascending=[True,False],kind='stable')
         .drop_duplicates('소유자_인물ID'))
    rows['2 인원 기준'][y]=(rep['소유자_거주지그룹']==NATIVE).mean()*100
    # 3 필지
    o=d.drop_duplicates('물건ID')[['부지ID','물건ID','대지권비율']].copy()
    has=o['대지권비율'].notna()
    o['sum']=o.groupby('부지ID')['대지권비율'].transform('sum')
    o['nland']=(~has).groupby(o['부지ID']).transform('sum')
    o['share']=np.where(has,o['대지권비율'],np.where(o['sum']>0,(1-o['sum']).clip(lower=0)/o['nland'],1/o['nland']))
    o['share']=o['share']/o.groupby('부지ID')['share'].transform('sum')
    p=d[['부지ID','물건ID','소유자_거주지그룹','소유지분_퍼센트']].merge(o[['물건ID','share']],on='물건ID',how='left')
    p['ps']=p.groupby('물건ID')['소유지분_퍼센트'].transform('sum')
    p['pw']=p['share']*p['소유지분_퍼센트']/p['ps']
    rows['3 필지 기준'][y]=p.loc[p['소유자_거주지그룹']==NATIVE,'pw'].sum()/p['pw'].sum()*100
    chk.append((y,p['pw'].sum(),p['부지ID'].nunique(),p['pw'].isna().sum()))
    # 4 면적
    ar=d['보유대지면적_㎡']
    rows['4 면적 기준'][y]=ar[nat].sum()/ar.sum()*100
out=pd.DataFrame(rows).T[YEARS].round(2)
out.index=['물건 기준','인원 기준','필지 기준','면적 기준','물건 기준(국공유 제외)']
out.to_csv('work/검산.csv',encoding='utf-8-sig')
print(out.to_csv())
print(' / '.join(f"{y}: {s:.4f} vs {n}" for y,s,n,_ in chk), '| NaN:',sum(c[3] for c in chk))
print('OK' if all(abs(s-n)<1e-6 for _,s,n,_ in chk) else 'MISMATCH')
