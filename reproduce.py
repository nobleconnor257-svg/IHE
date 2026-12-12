"""Reconstruct correctness tables and audit the information in reporting formats.

Run python3 reproduce.py from any folder. Python 3.9+ standard library only.
All counts and all comparisons, including rounding ties, use exact arithmetic.
"""
from pathlib import Path
from fractions import Fraction as Q
from itertools import product
import csv
from math import ceil, floor

ROOT=Path(__file__).resolve().parent
OUT=ROOT/'results'
OUT.mkdir(exist_ok=True)

def read():
    for row in csv.reader((ROOT/'source_cells.csv').open(encoding='utf-8')):
        task,doi,source,n,unit,*cells=row
        if task=='task': continue
        if unit=='percent':
            cells=[unique_count(p,int(n)) for p in cells]
        else:
            cells=list(map(int,cells))
        assert sum(cells)==int(n)
        yield task,cells

def unique_count(p,n):
    matches=list(invert(n,int(Q(p)*100),2))
    if len(matches)!=1:
        raise ValueError(('non-unique rounded percentage',p,n,matches))
    return matches[0]

def report(x,n,dec):
    # Percent in units of 10^(-dec) percentage points. Round half upward.
    return (200*10**dec*x+n)//(2*n)

def invert(n,record,dec):
    sc=200*10**dec
    return range(max(0,ceil(Q(n*(2*record-1),sc))), min(n+1,ceil(Q(n*(2*record+1),sc))))

def margins(cells):
    a,b,c,d,e,f,g,h=cells
    return (c+d+g+h,g+h,d+h,a+b+e+f,e+f,b+f)

def bounds(m):
    n1,i1,f1,n0,i0,f0=m
    if not (0<=i1<=n1 and 0<=f1<=n1 and 0<=i0<=n0 and 0<=f0<=n0):
        raise ValueError('inconsistent margins')
    return max(0,f1-i1), min(n1-i1,f1), max(0,i0-f0),min(i0,n0-f0)

def table(m,r,l):
    n1,i1,f1,n0,i0,f0=m
    return (n0-f0-l,f0-i0+l,n1-i1-r,r,l,i0-l,i1-f1+r,f1-r)

def contrast(m,r,l):
    n1,i1,f1,n0,i0,f0=m
    if n1==i1 or i0==0: raise ValueError('empty opportunity set')
    return 100*(Q(r,n1-i1)-Q(l,i0))

def interval(m,tlo=None,thi=None):
    """Sharp endpoints over compatible T values, using the two extreme corners.
    Return (min contrast,max contrast,attaining pairs) or None for empty input.
    """
    n1,i1,f1,n0,i0,f0=m
    a,b,c,d=bounds(m)
    k=f1-i1+i0-f0
    lo=a+c if tlo is None else max(a+c,ceil(Q(tlo+k,2)))
    hi=b+d if thi is None else min(b+d,floor(Q(thi+k,2)))
    if lo>hi: return None
    # minimize at smallest possible r, then largest l conditional on r. Reverse for max.
    x=max(a,lo-d)
    y=min(b,hi-c)
    low=(x,min(d,hi-x))
    high=(y,max(c,lo-y))
    return contrast(m,*low),contrast(m,*high),low,high

def profiles(m,t,dec_m=None,dec_t=None):
    """Lose precision in four accuracy percentages and/or the change percentage.
    Subgroup sizes are exact. dec=None denotes exact integer counts.
    """
    n1,i1,f1,n0,i0,f0=m
    def candidates(x,n,dec):
        return [x] if dec is None else invert(n,report(x,n,dec),dec)
    sets=[candidates(x,n,dec_m) for x,n in [(i1,n1),(f1,n1),(i0,n0),(f0,n0)]]
    ts=candidates(t,n0+n1,dec_t)
    result=[]
    for i,j,k,v in product(*sets):
        mm=(n1,i,j,n0,k,v)
        e=interval(mm,ts[0],ts[-1])
        if e is not None: result.append((e[0],e[1],mm,e[2],e[3]))
    low=min(result,key=lambda r:r[0])
    high=max(result,key=lambda r:r[1])
    return (len(result),low[0],high[1],low[2],low[3],high[2],high[4])

def write(name,rows):
    def fmt(num):
        if isinstance(num,Q): return f'{float(num):.8f}'
        return num
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:
        csv.writer(f).writerows([[fmt(x) for x in row] for row in rows])

def analyze():
    summary=[['task','N1','I1','F1','N0','I0','F0','repairs','losses','T','gain_pp','repair_pct','loss_pct','contrast_pp','minR','maxR','minL','maxL','margins_pairs','pooled_pairs','first_nonnegative_T','first_positive_T']]
    precision=[['task','margins_decimals','T_decimals','feasible_margin_sets','low_pp','high_pp','margins_at_low','pair_at_low','margins_at_high','pair_at_high']]
    regimes=[['task','format','low_pp','high_pp','min_pair','max_pair']]
    witnesses=[['task','case','T','pp','000','001','010','011','100','101','110','111']]
    for name,cells in read():
        m=margins(cells)
        n1,i1,f1,n0,i0,f0=m
        R,L=cells[3],cells[4]
        T=sum(cells[j] for j in [1,3,4,6])
        assert list(table(m,R,L))==cells
        assert (n1,n0)==(19*((n0+n1)//24),5*((n0+n1)//24))
        a,b,c,d=bounds(m)
        k=f1-i1+i0-f0
        assert T==2*(R+L)-k
        exact=interval(m,T,T)
        nm=min(b,R+L-c)-max(a,R+L-d)+1
        rows=[['T','minimum_pp','maximum_pp','pair_count','min_R','max_R']]
        for t in range(2*(a+c)-k,2*(b+d)-k+1,2):
            v,w,low,high=interval(m,t,t)
            rows.append([t,v,w,high[0]-low[0]+1,low[0],high[0]])
        write(name+'_by_T',rows)
        first=next((v[0] for v in rows[1:] if v[2]>=0),None)
        positive=next((v[0] for v in rows[1:] if v[2]>0),None)
        assert sum(x[3] for x in rows[1:])==(b-a+1)*(d-c+1)
        for label,vals in [('margins',interval(m)),('cap',interval(m,0,T)),('pooled',exact),('full',(contrast(m,R,L),)*2+((R,L),)*2)]:
            regimes.append([name,label,*vals])
        for description,pair in [('published or inferred',(R,L)),('pooled minimum',exact[2]),('pooled maximum',exact[3]),('last before crossing',interval(m,first-2,first-2)[3]),('first nonnegative',interval(m,first,first)[3])]:
            r,l=pair
            cs=table(m,r,l)
            assert min(cs)>=0 and margins(cs)==m
            witnesses.append([name,description,2*(r+l)-k,contrast(m,r,l),*cs])
        summary.append([name,*m,R,L,T,Q(100*(f1+f0-i1-i0),n1+n0),Q(100*R,n1-i1),Q(100*L,i0),contrast(m,R,L),a,b,c,d,(b-a+1)*(d-c+1),nm,first,positive])
        for dm,dt in [(None,0),(1,1),(1,0),(0,None),(0,0)]:
            precision.append([name,*[('exact' if x is None else x) for x in (dm,dt)],*profiles(m,T,dm,dt)])
    for fname,rows in [('summary',summary),('precision',precision),('regimes',regimes),('witnesses',witnesses)]:
        write(fname,rows)
    print('Wrote tables to',OUT)
if __name__=='__main__':
    analyze()
