"""Alternative enumeration of every compatible whole-percent display.
No imports from reproduce.py. Assumes exact advice group sizes and half-up rounding.
Iterate over the stratum totals and individual repair counts. Compute the feasible
range of loss counts for EACH such combination by direct cell completion.
"""
from itertools import product
from fractions import Fraction
from math import ceil

def options(n, shown):
    return [x for x in range(n+1) if (200*x+n)//(2*n)==shown]

def verify(name,n1,n0,display):
    a,b,c,d,t=display
    totals=options(n1+n0,t)
    mn,mx=totals[0],totals[-1]
    low,high=Fraction(1),Fraction(-1)
    count=rows=0
    for i,f,j,g in product(options(n1,a),options(n1,b),options(n0,c),options(n0,d)):
        # right to wrong with good advice has size R+i-f.
        # wrong to right with bad advice has size L+g-j.
        maxchanges=mx-abs(g-j)
        r0=max(0,f-i)
        r1=min(n1-i,f,(maxchanges+f-i)//2)
        if r0>r1: continue
        p=n1-i
        bestlo,besthi=2*p*j,-2*p*j
        for r in range(r0,r1+1):
            spare=2*r+i-f+g-j
            least=max(0,j-g,(mn-spare+1)//2)
            most=min(j,n0-g,(mx-spare)//2)
            if least>most: continue
            rows+=most-least+1
            bestlo=min(bestlo,r*j-most*p)
            besthi=max(besthi,r*j-least*p)
        if bestlo<=besthi:
            count+=1
            low=min(low,Fraction(bestlo,p*j))
            high=max(high,Fraction(besthi,p*j))
    print(name,display,count,'feasible margin combinations,',rows,'compatible tables,',
          'bounds in pp',float(low*100),float(high*100))
    return count,low*100,high*100

if __name__=='__main__':
    k,a,b=verify('Dermatology',4237,1115,[67,70,51,44,4])
    assert k==213933 and a==100*(Fraction(86,1378)-Fraction(121,574)) and b==100*(Fraction(170,1418)-Fraction(68,564))
    k,a,b=verify('Art',4636,1220,[62,73,51,34,13])
    assert k==304704 and a==100*(Fraction(465,1739)-Fraction(272,628)) and b==100*(Fraction(574,1784)-Fraction(197,617))
    print('Whole-percentage endpoint checks passed.')
