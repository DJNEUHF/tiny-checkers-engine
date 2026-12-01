import json as j,os,urllib.request as R
U=os.getenv("MAKEFUN_ENV_URL")
SJ=[[0]*4 for _ in[0]*32]
DR=[1,1,-1,-1];DF=[-1,1]*2
G=range(4);D=((),(0,1),G,(2,3),G)
A=[0,0,2,4,7,17,31,0]
MTAB=[0]*32;KTAB=[0]*32
for s in range(32):
 r=s>>2;f=s*2%8+(r&1)
 for d in G:
  a=r+DR[d];b=f+DF[d];c=a+DR[d];e=b+DF[d]
  SJ[s][d]=(4*a+b//2 if 0<=a<8>b>=0 else-1,4*c+e//2 if 0<=c<8>e>=0 else-1)
 MTAB[s]=A[r]+3*(1<r<6)*(1<f<6)-(f%7<1)+(r<1)*[0,0,14,0,10,0,14,0][f]
 KTAB[s]=4*(min(f,7-f)+min(r,7-r))-8
V=[0,100,130,-100,-130]
P=[[0]*32,MTAB,KTAB]+[[-x for x in t[::-1]]for t in(MTAB,KTAB)]
def gen(b,s):
 c=[];q=[]
 for i in range(32):
  p=b[i]
  if p==0 or(p<3)==s:continue
  for d in D[p]:
   m,j=SJ[i][d]
   if m<0:continue
   if b[m]<1:q.append((i,m,[],(p%2)*(m>>2==7-(p>2)*7),p,[i,m]))
   elif(b[m]<3)==s:
    if j+1 and b[j]<1:_cap(b,i,i,j,[m],[i],p,c,s)
 return c or q
def _cap(b,o,f,t,j,pa,p,c,s):
 if(p%2)*(t>>2==7-(p>2)*7):c.append((o,t,j,1,p,pa+[t]));return
 v=b[j[-1]]
 b[f]=0;b[j[-1]]=0
 b[t]=p;fd=False
 for d in D[p]:
  m,jj=SJ[t][d]
  if m+1 and b[m]and(b[m]<3)==s:
   if jj+1 and b[jj]<1:fd=True;_cap(b,o,t,jj,j+[m],pa+[t],p,c,s)
 if not fd:c.append((o,t,j,0,p,pa+[t]))
 b[t]=0;b[f]=p;b[j[-1]]=v
def ap(b,m,c=0):
 global MT,PS,NN,TK
 if not c:
  f,t,j,cr,p,_=m;c=[[f,p,0],[t,0,p+cr]]*(f!=t)+[[x,b[x],0]for x in j]
 for d in c:
  x,o,n=d;MT+=V[n]-V[o];PS+=P[n][x]-P[o][x];NN+=(n>0)-(o>0);TK+=(n-o)<<3*x;b[x]=n;d[1]=n;d[2]=o
 return c
TT={};HIST={};NODES=0;BUDGET=0
KILL=[[0,0]for _ in[0]*64]
def order_moves(ms,tm,pl,b):
 k=KILL[pl]
 return sorted(ms,key=lambda m:-((t:=m[:2])and(1000000 if tm and t==tm[:2]else 100000+100*sum(2-b[x]%2 for x in m[2])+50*m[3]if m[2]else 90000 if t==k[0]else 80000 if t==k[1]else HIST.get(t,0))))
def negamax(b,s,d,a,be,pl,q):
 global NODES
 NODES+=1
 if NODES>=BUDGET:return a
 if q>=40:return 0
 k=TK|s<<96|q<<97
 e=TT.get(k)
 if e and e[0]>=d:
  if e[2]<1:return e[1]
  if e[2]<2 and e[1]<=a:return a
  if e[2]>1 and e[1]>=be:return be
 if d<=0:
  st=(MT+PS*(124-NN)//100+MT*(24-NN)//64-max(0,q-24)*MT//20)*(1-2*s)+2
  if st>=be:return be
  if st>a:a=st
 ms=gen(b,s)
 if d<=0:ms=[m for m in ms if m[2]or m[3]]
 if not ms:return a if d<=0 else pl-10**5
 tm=e and e[3]
 ms=order_moves(ms,tm,pl,b)
 bst=a if d<=0 else-10**6;bm=0;fl=1
 for i,m in enumerate(ms):
  c=ap(b,m)
  nq=0 if m[2]else q+1
  dd=d-1+(len(ms)<2 or m[3])
  sc=-negamax(b,1-s,dd-(i>1 and d>2 and not m[2]),*(-a-1,-a)if i else(-be,-a),pl+1,nq)
  if i and a<sc<be:sc=-negamax(b,1-s,dd,-be,-a,pl+1,nq)
  ap(b,m,c)
  if NODES>=BUDGET:return a
  if sc>bst:bst=sc;bm=m
  if sc>a:
   a=sc;fl=0
   if a>=be:
    fl=2
    if not m[2]:
     w=KILL[pl]
     if m[:2]!=w[0]:w[1]=w[0];w[0]=m[:2]
     HIST[m[:2]]=HIST.get(m[:2],0)+d*d
    break
 if NODES<BUDGET:TT[k]=(d,bst,fl,bm)
 return bst
def post(p,d):
 r=R.Request(U+p,j.dumps(d).encode())
 with R.urlopen(r,timeout=30)as x:return j.loads(x.read())
def main():
 global NODES,BUDGET,MT,PS,NN,TK
 u=0;mm=0
 try:
  while True:
   g=post("/game",{})
   if g["status"]=="done":break
   gn=g["game"]
   while g["status"]=="your_move":
    ps=g["position"].split();b=list(map(".bBwW".find,ps[0]));s=ps[1]!='b';q=int(ps[2])
    MT=PS=NN=TK=0
    for i,p in enumerate(b):
     if p:MT+=V[p];PS+=P[p][i];NN+=1;TK|=p<<3*i
    dn=max(1,556-gn*22-mm)
    bu=max(6000,min(60000,(12e6-u)//dn))
    if NN<=10:bu=min(90000,bu*2)
    NODES=0;BUDGET=bu
    ms=gen(b,s)
    if not ms:break
    if len(ms)==1:mv=ms[0]
    else:
     ms=order_moves(ms,None,0,b)
     mv=ms[0]
     for d in range(1,40):
      a=-10**6;cur=0
      for m in ms:
       c=ap(b,m)
       nq=0 if m[2]else q+1
       sc=-negamax(b,1-s,d-1+m[3],-10**6,-a,1,nq)
       ap(b,m,c)
       if NODES>=BUDGET:break
       if sc>a:a=sc;cur=m
      if NODES>=BUDGET:break
      if cur:mv=cur;ms.remove(mv);ms.insert(0,mv)
    u+=NODES
    ms="".join(chr(97+x*2%8+(x>>2&1))+str(x//4+1)for x in mv[5])
    g=post("/move",{"game":gn,"move":ms})
    mm+=1
    if g["status"]!="your_move":
     if g["status"]=="done":return
     break
 except Exception as e:print(e);exit(1)
main()
