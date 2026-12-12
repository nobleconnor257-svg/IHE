"""Verify the extra seven-percentage art counterexample in Section 5.4."""
from reproduce import read, report, margins, contrast, table
def dashboard(x):
    n,i,f,h,j,g=margins(x)
    t=sum(x[z] for z in (1,3,4,6))
    return [report(c,m,0) for c,m in [(i,n),(f,n),(j,h),(g,h),(t,n+h),(i+j,n+h),(f+g,n+h)]]
if __name__=='__main__':
    original=dict(read())['Art']
    alt=table((4636,2868,3407,1220,617,420),566,197)
    assert min(alt)>=0 and dashboard(alt)==dashboard(original)==[62,73,51,34,13,60,65]
    for cs in (original,alt):
        print(cs, dashboard(cs),float(contrast(margins(cs),cs[3],cs[4])))
