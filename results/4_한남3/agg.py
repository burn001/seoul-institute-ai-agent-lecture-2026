# data.json 집계 (정의 A~E는 calc.py 로직 그대로, 21개 연도)
import glob, json, numpy as np, pandas as pd
IN='data/'
YEARS=list(range(2002,2023))
G='소유자_거주지그룹'
frames=[]
for y in YEARS:
    f=glob.glob(IN+f'*스냅샷_{y}-01.csv')[0]
    d=pd.read_csv(f,encoding='utf-8-sig'); d['연도']=y; frames.append(d)
df=pd.concat(frames,ignore_index=True)
df['native']=(df[G]=='구역 내 거주'); df['pub']=(df[G]=='국공유지·공공기관')
pct=lambda n,d:float(n/d*100)

o=df.drop_duplicates(['연도','물건ID'])[['연도','부지ID','물건ID','대지권비율']].copy()
o['has']=o['대지권비율'].notna()
o['sum']=o.groupby(['연도','부지ID'])['대지권비율'].transform('sum')
o['nl']=(~o['has']).groupby([o['연도'],o['부지ID']]).transform('sum')
o['share']=np.where(o['has'],o['대지권비율'],np.where(o['sum']>0,(1-o['sum']).clip(lower=0)/o['nl'],1/o['nl']))
o['share']=o['share']/o.groupby(['연도','부지ID'])['share'].transform('sum')
p=df.merge(o[['연도','물건ID','share']],on=['연도','물건ID'],how='left')
p['psum']=p.groupby(['연도','물건ID'])['소유지분_퍼센트'].transform('sum')
p['w_obj']=p['소유지분_퍼센트']/p['psum']
p['w_parcel']=p['share']*p['w_obj']
rep=(df.assign(_a=df['보유대지면적_㎡'].fillna(-1)).sort_values(['연도','소유자_인물ID','_a'],ascending=[True,True,False]).drop_duplicates(['연도','소유자_인물ID']))

defs={k:[] for k in 'ABCDE'}; size={k:[] for k in ['rows','objects','parcels','owners']}
groups={}; gu={}
SEOUL25=['종로구','중구','용산구','성동구','광진구','동대문구','중랑구','성북구','강북구','도봉구','노원구','은평구','서대문구','마포구','양천구','강서구','구로구','금천구','영등포구','동작구','관악구','서초구','강남구','송파구','강동구']
for y in YEARS:
    a=p[p.연도==y]
    defs['A'].append(pct(a.loc[a.native,'w_obj'].sum(),a.w_obj.sum()))
    r=rep[rep.연도==y]; defs['B'].append(pct(r.native.sum(),len(r)))
    defs['C'].append(pct(a.loc[a.native,'w_parcel'].sum(),a.w_parcel.sum()))
    b=a.dropna(subset=['보유대지면적_㎡']); defs['D'].append(pct(b.loc[b.native,'보유대지면적_㎡'].sum(),b['보유대지면적_㎡'].sum()))
    c=a[~a.pub]; defs['E'].append(pct(c.loc[c.native,'w_obj'].sum(),c.w_obj.sum()))
    tot=a.w_obj.sum()
    gs=a.groupby(G)['w_obj'].sum()/tot*100
    for k,v in gs.items(): groups.setdefault(k,[None]*len(YEARS))[y-2002]=float(v)
    out=a[(a['소유자_인물유형']=='개인')&(a[G]!='구역 내 거주')]
    for (sido,sgg),w in out.groupby(['소유자_주소_시도','소유자_주소_시군구'])['w_obj'].sum().items():
        if sido=='서울특별시' and sgg in SEOUL25: key=sgg
        elif sido=='경기도' and sgg=='성남시 분당구': key='성남시 분당구'
        else: continue
        gu.setdefault(key,[0.0]*len(YEARS))[y-2002]+=float(w/tot*100)
    size['rows'].append(len(a)); size['objects'].append(int(a.물건ID.nunique()))
    size['parcels'].append(int(a.부지ID.nunique())); size['owners'].append(int(a.소유자_인물ID.nunique()))
for k in groups: groups[k]=[0.0 if v is None else v for v in groups[k]]
for k in SEOUL25+['성남시 분당구']: gu.setdefault(k,[0.0]*len(YEARS))

# 취득: (물건,소유자,취득일) 1건, 취득 다음 해 1월 1일 스냅샷에 처음 보인 것만
x=df.dropna(subset=['취득일']).copy()
x=x.sort_values('연도').drop_duplicates(['물건ID','소유자_인물ID','취득일'],keep='first')
x['acq']=x['취득일'].str[:4].astype(int)
x=x[x['연도']==x['acq']+1]
AY=list(range(2001,2022))
acq={'years':AY}
for g in groups:
    s=x[x[G]==g].groupby('acq').size()
    acq[g]=[int(s.get(yy,0)) for yy in AY]

r=lambda l:[round(v,4) for v in l]
data={'years':YEARS,'definitions':{k:r(v) for k,v in defs.items()},'groups':{k:r(v) for k,v in groups.items()},
 'gu':{k:r(v) for k,v in gu.items()},'acquisitions':acq,'size':size,'rows_total':int(sum(size['rows']))}
json.dump(data,open('data.json','w',encoding='utf-8'),ensure_ascii=False)
# 검산
print('그룹합',set(round(sum(groups[k][i] for k in groups),3) for i in range(21)))
for y in (2002,2022):
    i=y-2002; print(y,'A',round(defs['A'][i],1),{k:round(v[i],1) for k,v in groups.items()})
    print(' gu top5',sorted(((round(v[i],2),k) for k,v in gu.items()),reverse=True)[:5])
print('gu 합 2002/2022',round(sum(v[0] for v in gu.values()),1),round(sum(v[20] for v in gu.values()),1))
print('acq 총',sum(sum(v) for k,v in acq.items() if k!='years'),'rows_total',data['rows_total'])
