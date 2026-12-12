"""Report sharp bounds from exact margins and optionally a pooled count or range."""
import argparse
from reproduce import interval, bounds

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('counts',nargs=6,type=int,metavar='COUNT',help='N1 I1 F1 N0 I0 F0, in that order')
    parser.add_argument('--changes',nargs='+',type=int,help='exact count T, or inclusive minimum and maximum T')
    args=parser.parse_args()
    m=tuple(args.counts)
    n,i,f,h,j,g=m
    try:
        a,b,c,d=bounds(m)
    except ValueError:
        parser.error('Stratum sizes must be nonnegative. Initial and final correct counts must be between zero and their group size.')
    ts=args.changes if args.changes is not None else [0,n+h]
    if len(ts) not in (1,2) or not 0<=ts[0]<=ts[-1]<=n+h:
        parser.error('Specify one valid change count or two ordered endpoints in [0, total trials].')
    if i==n or j==0:
        parser.error('At least one opportunity denominator is zero. The contrast is undefined.')
    ans=interval(m,ts[0],ts[-1])
    if ans is None:
        parser.error('No joint table is consistent with those counts.')
    low,high,x,y=ans
    print('Opportunities for repair and loss:',n-i,j)
    for label,z,(r,l) in [('Minimum',low,x),('Maximum',high,y)]:
        print(f'{label} D = {float(z):+.6f} percentage points with {r} repairs and {l} losses.')
    print('Every compatible table has a higher loss rate.' if high<0 else
          'Every compatible table has a higher repair rate.' if low>0 else
          'The report does not establish a strict ordering.')
    r=max(a,((n-i)*c+j-1)//j)
    if r<=b: print('First T permitting D >= 0 with these margins alone:',2*(r+c)-(f-i+j-g))
    else: print('No T permits D >= 0 with these margins.')
if __name__=='__main__':
    main()
