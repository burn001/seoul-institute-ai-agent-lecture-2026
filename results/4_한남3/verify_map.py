import pandas as pd, csv
B="data/한남3_소유자_스냅샷_%d-01.csv"
out=[]
for y in (2002,2022):
    d=pd.read_csv(B%y,encoding='utf-8-sig')
    d['p']=pd.to_numeric(d['소유지분_퍼센트'],errors='coerce')
    s=d.groupby('물건ID')['p'].transform('sum')
    n=d['물건ID'].nunique()
    bad=(s.isna()|(s<=0)).sum()
    d['w']=d['p']/s
    print(y,'rows',len(d),'objects',n,'sum w',round(d['w'].sum(),4),'bad',bad,'p na',d['p'].isna().sum())
    tot=d['w'].sum()
    g=d.groupby('소유자_거주지그룹',dropna=False)['w'].sum()/tot*100
    for k,v in g.items(): out.append((y,'groups',k,v))
    m=(d['소유자_인물유형']=='개인')&(d['소유자_거주지그룹']!='구역 내 거주')
    x=d[m].copy()
    if y==2022: print(x[x['소유자_주소_시도']=='경기도']['소유자_주소_시군구'].value_counts().head(8).to_dict())
    seoul=x[x['소유자_주소_시도']=='서울특별시'].groupby('소유자_주소_시군구')['w'].sum()
    bd=x[(x['소유자_주소_시도']=='경기도')&(x['소유자_주소_시군구'].astype(str).str.contains('분당'))]['w'].sum()
    r=(seoul/tot*100).to_dict(); r['성남시 분당구']=bd/tot*100
    for k,v in sorted(r.items(),key=lambda t:-t[1])[:5]: out.append((y,'gu',k,v))
with open('work/검산_지도.csv','w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['연도','종류','이름','값'])
    for y,t,k,v in out:w.writerow([y,t,k,f'{v:.2f}'])
for y in (2002,2022):
    print(y,'groups sum',round(sum(v for a,t,k,v in out if a==y and t=='groups'),2))
