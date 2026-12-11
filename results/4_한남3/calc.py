import glob, numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
IN='data/'
YEARS=[2002,2007,2012,2017,2022]
frames=[]
for y in YEARS:
    f=glob.glob(IN+f'*스냅샷_{y}-01.csv')[0]
    d=pd.read_csv(f,encoding='utf-8-sig'); d['연도']=y; frames.append(d)
df=pd.concat(frames,ignore_index=True)
G='소유자_거주지그룹'
df['native']=(df[G]=='구역 내 거주'); df['pub']=(df[G]=='국공유지·공공기관')
pct=lambda num,den:(num/den*100)

res={}; ev=[]
# 3) 필지 기준 (튜토리얼 6장)
o=df.drop_duplicates(['연도','물건ID'])[['연도','부지ID','물건ID','대지권비율']].copy()
o['has']=o['대지권비율'].notna()
o['sum']=o.groupby(['연도','부지ID'])['대지권비율'].transform('sum')
o['nl']=(~o['has']).groupby([o['연도'],o['부지ID']]).transform('sum')
o['share']=np.where(o['has'],o['대지권비율'],np.where(o['sum']>0,(1-o['sum']).clip(lower=0)/o['nl'],1/o['nl']))
o['share']=o['share']/o.groupby(['연도','부지ID'])['share'].transform('sum')
p=df.merge(o[['연도','물건ID','share']],on=['연도','물건ID'],how='left')
p['psum']=p.groupby(['연도','물건ID'])['소유지분_퍼센트'].transform('sum')
p['w_obj']=p['소유지분_퍼센트']/p['psum']            # 물건 1을 지분으로
p['w_parcel']=p['share']*p['w_obj']
# 2) 인원 기준
rep=(df.assign(_a=df['보유대지면적_㎡'].fillna(-1)).sort_values(['연도','소유자_인물ID','_a'],ascending=[True,True,False]).drop_duplicates(['연도','소유자_인물ID']))
rows={k:[] for k in ['1. 물건 기준','2. 인원 기준','3. 필지 기준','4. 면적 기준','5. 물건 기준(국공유 제외)']}
for y in YEARS:
    a=p[p.연도==y]
    rows['1. 물건 기준'].append(pct(a.loc[a.native,'w_obj'].sum(),a.w_obj.sum()))
    r=rep[rep.연도==y]; rows['2. 인원 기준'].append(pct(r.native.sum(),len(r)))
    rows['3. 필지 기준'].append(pct(a.loc[a.native,'w_parcel'].sum(),a.w_parcel.sum()))
    b=a.dropna(subset=['보유대지면적_㎡'])
    rows['4. 면적 기준'].append(pct(b.loc[b.native,'보유대지면적_㎡'].sum(),b['보유대지면적_㎡'].sum()))
    c=a[~a.pub]; rows['5. 물건 기준(국공유 제외)'].append(pct(c.loc[c.native,'w_obj'].sum(),c.w_obj.sum()))
    ev.append(dict(연도=y,행수=len(a),물건수=a.물건ID.nunique(),필지수=a.부지ID.nunique(),인물수=a.소유자_인물ID.nunique(),
        물건가중치합=round(a.w_obj.sum(),4),필지가중치합=round(a.w_parcel.sum(),4),
        검산일치=bool(np.isclose(a.w_parcel.sum(),a.부지ID.nunique())),면적결측행=int(a['보유대지면적_㎡'].isna().sum())))
out=pd.DataFrame(rows,index=YEARS).T
out['감소폭_%p(2002→2022)']=out[2002]-out[2022]
out=out.round(1); out.columns=[str(c) for c in out.columns]; out.index.name='정의'
out.to_csv('result.csv',encoding='utf-8-sig')
pd.DataFrame(ev).to_csv('work/근거.csv',index=False,encoding='utf-8-sig')
print(out.to_csv()); print(pd.DataFrame(ev).to_string(index=False))
plt.rcParams['font.family']='Malgun Gothic'; plt.rcParams['axes.unicode_minus']=False
fig,ax=plt.subplots(figsize=(10,6))
for k,v in rows.items(): ax.plot(YEARS,v,marker='o',label=k)
ax.scatter([2002,2007,2022],[54.1,33,16.1],marker='*',s=250,color='k',zorder=5,label='기사 수치')
for x,yv in zip([2002,2007,2022],[54.1,33,16.1]): ax.annotate(f'{yv}',(x,yv),textcoords='offset points',xytext=(8,6))
ax.set_xticks(YEARS); ax.set_ylabel('원주민(구역 내 거주) 몫, %'); ax.set_title('한남3구역 원주민 비율: 정의별 비교')
ax.grid(alpha=.3); ax.legend(); fig.tight_layout(); fig.savefig('chart.png',dpi=150)
