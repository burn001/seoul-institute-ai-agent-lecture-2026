import pandas as pd, numpy as np
IN = './data/'  # 뉴스타파 공개 데이터(한남3_소유자_스냅샷_YYYY-01.csv)를 받아 이 폴더에 둡니다
YEARS=[2002,2007,2012,2017,2022]
NAMES=['1 물건 기준','2 인원 기준','3 필지 기준','4 면적 기준','5 국공유 제외 물건 기준']

def share_w(d):
    """물건 안 지분 가중치. 비었거나 합 0이면 행 수로 균등. (일부만 빈 경우 빈 값은 0으로 봄)"""
    s=d['소유지분_퍼센트'].fillna(0).clip(lower=0)
    tot=s.groupby(d['물건ID']).transform('sum')
    n=d.groupby('물건ID')['물건ID'].transform('size')
    return np.where(tot>0, s/tot.where(tot>0,1), 1.0/n)

def obj_rate(d):
    d=d.copy(); d['w']=share_w(d); d['nat']=(d['소유자_한남3구역_거주']=='Y')
    return (d['w']*d['nat']).sum()/d['물건ID'].nunique()

rows={n:[] for n in NAMES}; ev=[]
for y in YEARS:
    d=pd.read_csv(f'{IN}한남3_소유자_스냅샷_{y}-01.csv',encoding='utf-8-sig')
    d['nat']=(d['소유자_한남3구역_거주']=='Y')
    d['면적']=d['보유대지면적_㎡'].fillna(0)
    # 1
    rows[NAMES[0]].append(obj_rate(d))
    # 2
    p=d.reset_index().sort_values(['소유자_인물ID','면적','index'],ascending=[True,False,True])
    p=p.drop_duplicates('소유자_인물ID',keep='first')
    rows[NAMES[1]].append(p['nat'].mean())
    # 3
    d['sw']=share_w(d)
    ob=d.drop_duplicates('물건ID')[['물건ID','부지ID','대지권비율']].copy()
    ob['r']=ob['대지권비율'].fillna(1.0)
    ob['pw']=ob['r']/ob.groupby('부지ID')['r'].transform('sum')
    # 비율 합이 0인 부지(방어)
    ob['pw']=ob['pw'].fillna(1.0/ob.groupby('부지ID')['물건ID'].transform('size'))
    d=d.merge(ob[['물건ID','pw']],on='물건ID',how='left')
    d['rw']=d['pw']*d['sw']
    nsite=d['부지ID'].nunique()
    rows[NAMES[2]].append((d['rw']*d['nat']).sum()/nsite)
    # 4
    rows[NAMES[3]].append(d.loc[d['nat'],'면적'].sum()/d['면적'].sum())
    # 5
    e=d[d['소유자_거주지그룹']!='국공유지·공공기관'].copy()
    rows[NAMES[4]].append(obj_rate(e))
    ev.append(dict(연도=y,행수=len(d),물건수=d['물건ID'].nunique(),부지수=nsite,
        인물수=d['소유자_인물ID'].nunique(),필지가중치합=round(d['rw'].sum(),6),
        부지수_일치=abs(d['rw'].sum()-nsite)<1e-6,
        지분비어있는행=int(d['소유지분_퍼센트'].isna().sum()),
        인물ID빈행=int(d['소유자_인물ID'].isna().sum()),
        국공유제외후_물건수=e['물건ID'].nunique()))
res=pd.DataFrame({n:[round(v*100,1) for v in rows[n]] for n in NAMES},index=YEARS).T
res.columns=[str(y) for y in YEARS]
res['감소폭_%p']=(res['2022']-res['2002']).round(1)
res.index.name='정의'
res.to_csv('result.csv',encoding='utf-8-sig')
pd.DataFrame(ev).to_csv('work/근거.csv',index=False,encoding='utf-8-sig')
print(res.to_string()); print(pd.DataFrame(ev).to_string(index=False))
