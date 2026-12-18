"""원본 글자와 한글의 실제 픽셀 범위 비교. 출력: 종류별 오차"""
import sys,json,numpy as np;sys.path.insert(0,'tools')
import imgkr,seg,zpc
from tim2 import Tim2
ink=imgkr.ib
def new(i):
    u=seg.U[i]; return np.array(Tim2(zpc.unz(open(imgkr.B0+u[0],'rb').read()),u[2]).img())
def main(show=0):
    imgkr.run(); rows=[]
    N={}
    for i,k,b,t in imgkr.LOG:
        if i not in N: N[i]=new(i)
        o=np.array(seg.load(i)); p=ink(o,k,b); q=ink(N[i],k,b,2 if k=='A' else 0)
        if p is None or q is None: rows.append((i,k,b,t,None)); continue
        rows.append((i,k,b,t,(q[3]-q[1]-(p[3]-p[1]),(q[1]+q[3]-p[1]-p[3])/2,(q[0]+q[2]-p[0]-p[2])/2,q[0]-p[0],q[2]-q[0]-(p[2]-p[0]),p[3]-p[1])))
    for k in 'SGAHW':
        R=np.array([r[4] for r in rows if r[1]==k and r[4]])
        if len(R): print(k,len(R),'높이차',np.percentile(R[:,0],[5,25,50,75,95]),'세로중심차',np.percentile(R[:,1],[5,25,50,75,95]),'가로중심차',np.percentile(R[:,2],[5,25,50,75,95]),'왼쪽차',np.percentile(R[:,3],[5,50,95]),'원높이',np.bincount(R[:,5].astype(int)).argmax())
    print('측정불가',[(r[0],r[3]) for r in rows if not r[4]][:40])
    return rows
if __name__=='__main__': main()
