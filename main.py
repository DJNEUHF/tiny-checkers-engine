import json as j,os,urllib.request as R
U=os.getenv("MAKEFUN_ENV_URL")
SJ=[0]*32
DR=[1,1,-1,-1];DF=[-1,1]*2
G=range(4);D=((),(0,1),G,(2,3),G)
A=[0,0,2,4,7,17,31,0]
MTAB=[0]*32;KTAB=[0]*32
for s in range(32):
 r=s>>2;f=s%4*2+r%2
 SJ[s]=[tuple(4*x+y//2 if(x|y)>>3==0 else-1 for x,y in((r+DR[d],f+DF[d]),(r+2*DR[d],f+2*DF[d])))for d in G]
 MTAB[s]=A[r]+3*(1<r<6)*(1<f<6)-(f%7<1)+(r<1)*[0,0,14,0,10,0,14,0][f]
 KTAB[s]=4*(min(f,7-f)+min(r,7-r))-8
V=[0,100,130,-100,-130]
P=[[0]*32,MTAB,KTAB]+[[-x for x in t[::-1]]for t in(MTAB,KTAB)]
def gen(b,s):
 c=[];q=[]
 for i in range(32):
  p=b[i]
  if(p<3)==s:continue
  for d in D[p]:
   m,j=SJ[i][d]
   if m<0:continue
   if b[m]<1:q.append((i,m,[],(p%2)*(m>>2==7*(p<3)),p,[i,m]))
   elif(b[m]<3)==s:
    if j+1 and b[j]<1:_cap(b,i,i,j,[m],[i],p,c,s)
 return c or q
def _cap(b,o,f,t,j,pa,p,c,s):
 if(p%2)*(t>>2==7*(p<3)):c.append((o,t,j,1,p,pa+[t]));return
 v=b[j[-1]]
 b[f]=0;b[j[-1]]=0
 b[t]=p;fd=0
 for d in D[p]:
  m,jj=SJ[t][d]
  if m+1 and b[m]and(b[m]<3)==s:
   if jj+1 and b[jj]<1:fd=1;_cap(b,o,t,jj,j+[m],pa+[t],p,c,s)
 if not fd:c.append((o,t,j,0,p,pa+[t]))
 b[t]=0;b[f]=p;b[j[-1]]=v
def ap(b,m,c=0):
 global MT,PS,NN,TK
 if not c:
  f,t,j,cr,p,_=m;c=[[f,p,0],[t,0,p+cr]]*(f!=t)+[[x,b[x],0]for x in j]
 for d in c:
  x,o,n=d;MT+=V[n]-V[o];PS+=P[n][x]-P[o][x];NN+=(n>0)-(o>0);TK+=(n-o)<<3*x;b[x]=n;d[1:]=n,o
 return c
TT={};HIST={};NODES=0;BUDGET=0
KILL=[[0,0]for _ in[0]*64]
def order_moves(ms,tm,pl,b):
 k=KILL[pl];d={k[0]:9e4,k[1]:8e4}
 return sorted(ms,key=lambda m:-((t:=m[:2])and(1000000 if tm and t==tm[:2]else 100000+100*sum(2-b[x]%2 for x in m[2])+50*m[3]if m[2]else d.get(t,HIST.get(t,0)))))
def negamax(b,s,d,a,be,pl,q):
 global NODES
 NODES+=1
 if NODES>=BUDGET:return a
 if q>=40:return 0
 k=TK<<7|q*2|s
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
  sc=-negamax(b,1-s,dd-(i>1 and d>2 and not m[2]),-a-1 if i else-be,-a,pl+1,nq)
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
     if(t:=m[:2])!=w[0]:w[:]=t,w[0]
     HIST[t]=HIST.get(t,0)+d*d
    break
 if NODES<BUDGET:TT[k]=(d,bst,fl,bm)
 return bst
def post(p,d):
 r=R.Request(U+p,j.dumps(d).encode())
 return j.loads(R.urlopen(r,timeout=30).read())
def main():
 global NODES,BUDGET,MT,PS,NN,TK
 u=0;mm=0
 try:
  while True:
   g=post("/game",{})
   st=g["status"]
   if st=="done":break
   gn=g["game"]
   while st=="your_move":
    ps=g["position"].split();b=list(map(".bBwW".find,ps[0]));s=ps[1]>'b';q=int(ps[2])
    MT=PS=NN=TK=0
    for i,p in enumerate(b):MT+=V[p];PS+=P[p][i];NN+=p>0;TK|=p<<3*i
    ms=gen(b,s)
    if not ms:break
    dn=max(1,556-gn*22-mm)
    bu=max(6000,min(60000,(12e6-u)//dn))
    bu=min(90000,bu*(1+(NN<=10))*3//(2 if ms[0][2]else 3+(NN>=20))*(4+(q>=30))//4)
    NODES=0;BUDGET=bu
    if len(ms)==1:mv=ms[0]
    else:
     ms=order_moves(ms,None,0,b)
     mv=ms[0];pv=0
     for d in range(1,40):
      w=50
      while 1:
       a=pv-w;cur=0
       for m in ms:
        c=ap(b,m)
        nq=0 if m[2]else q+1
        sc=-negamax(b,1-s,d-1+m[3],-pv-w,-a,1,nq)
        ap(b,m,c)
        if NODES>=BUDGET:break
        if sc>a:a=sc;cur=m
       if -w<a-pv<w or(w:=w*4)>1e6:break
      if NODES>=BUDGET:break
      if cur:mv=cur;ms=[mv]+[m for m in ms if m!=mv];pv=a
    u+=NODES
    ms="".join(chr(97+x*2%8+x//4%2)+str(x//4+1)for x in mv[5])
    g=post("/move",{"game":gn,"move":ms})
    mm+=1
    st=g["status"]
    if st!="your_move":
     if st=="done":return
     break
 except Exception as e:print(e);exit(1)
main()
