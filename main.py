import json as j,os,urllib.request as R
U=os.getenv("MAKEFUN_ENV_URL")
Z=[[hash((i,p))for p in range(5)]for i in range(32)]
STEP=[[-1]*4 for _ in range(32)]
JUMP=[[-1]*4 for _ in range(32)]
DR=[1,1,-1,-1];DF=[-1,1,-1,1]
D=((),(0,1),range(4),(2,3),range(4))
A=[0,0,2,4,7,11,16,0]
MTAB=[0]*32;KTAB=[0]*32
for s in range(32):
	r=s>>2;f=(s&3)*2+(r&1)
	for d in range(4):
		a=r+DR[d];b=f+DF[d]
		if 0<=a<8>b>=0:STEP[s][d]=a*4+(b>>1)
		a+=DR[d];b+=DF[d]
		if 0<=a<8>b>=0:JUMP[s][d]=a*4+(b>>1)
	MTAB[s]=A[r]+3*(1<r<6)*(1<f<6)-(f%7==0)+(r==0)*[0,0,8,0,4,0,8,0][f]
	KTAB[s]=3*(min(f,7-f)+min(r,7-r))-6
V=[0,100,130,-100,-130]
P=[[0]*32,MTAB,KTAB,[-x for x in MTAB[::-1]],[-x for x in KTAB[::-1]]]
def gen(b,s):
	c=[];t=[]
	for i in range(32):
		p=b[i]
		if p==0 or(p<3)!=(s==0):continue
		for d in D[p]:
			m=STEP[i][d]
			if m<0:continue
			if b[m]==0:t.append((i,m,[],(p==1)*(m>=28)+(p==3)*(m<4),p,[i,m]))
			elif((b[m]<3)!=(p<3)):
				j=JUMP[i][d]
				if j>=0 and b[j]==0:_cap(b,i,i,j,[m],[i],p,c,s)
	return c if c else t
def _cap(b,o,f,t,j,pa,p,c,s):
	nb=list(b)
	for x in j+[f]:nb[x]=0
	cr=(p==1)*(t>=28)+(p==3)*(t<4)
	if cr:c.append((o,t,j,True,p,pa+[t]));return
	nb[t]=p;fd=False
	for d in D[p]:
		m=STEP[t][d]
		if m>=0 and nb[m]!=0 and((nb[m]<3)!=(p<3)):
			jj=JUMP[t][d]
			if jj>=0 and nb[jj]==0:fd=True;_cap(nb,o,t,jj,j+[m],pa+[t],p,c,s)
	if not fd:c.append((o,t,j,False,p,pa+[t]))
def apply_move(b,m):
	f,t,j,cr,p,_=m;nb=list(b)
	for x in j+[f]:nb[x]=0
	nb[t]=p+1 if cr else p
	return nb
TT={};HIST={};NODES=0;BUDGET=0
KILL=[[0,0]for _ in range(64)]
def order_moves(ms,tm,pl,b):
	k=KILL[pl]
	return sorted(ms,key=lambda m:-(1000000 if tm and m[:2]==tm[:2]else 100000+sum(100+100*(b[x]%2==0)for x in m[2])+50*m[3]if m[2]else 90000 if k[0]and m[:2]==k[0][:2]else 80000 if k[1]and m[:2]==k[1][:2]else HIST.get(m[:2],0)))
def negamax(b,s,d,a,be,pl,q):
	global NODES
	NODES+=1
	if NODES>=BUDGET:return a
	if q>=40:return 0
	h=s*2654435761
	for i,p in enumerate(b):
		if p:h^=Z[i][p]
	k=(h,q)
	e=TT.get(k)
	if e and e[0]>=d:
		if e[2]==0:return e[1]
		if e[2]==1 and e[1]<=a:return a
		if e[2]==2 and e[1]>=be:return be
	if d<=0:
		mt=0;ps=0;n=0
		for i,p in enumerate(b):
			if p:mt+=V[p];ps+=P[p][i];n+=1
		st=mt+ps+mt*(24-n)//96
		if s:st=-st
		if st>=be:return be
		if st>a:a=st
	ms=gen(b,s)
	if d<=0:ms=[m for m in ms if m[2]]
	if not ms:return a if d<=0 else pl-10**5
	tm=e[3]if e else None
	ms=order_moves(ms,tm,pl,b)
	bst=a if d<=0 else -10**6;bm=None;fl=1
	for m in ms:
		nb=apply_move(b,m)
		nq=0 if m[2]else q+1
		sc=-negamax(nb,1-s,d-1,-be,-a,pl+1,nq)
		if NODES>=BUDGET:return a
		if sc>bst:
			bst=sc;bm=m
			if sc>a:
				a=sc;fl=0
				if a>=be:
					fl=2
					if not m[2]:
						w=KILL[pl]
						if not w[0]or m[:2]!=w[0][:2]:w[1]=w[0];w[0]=m
						HIST[m[:2]]=HIST.get(m[:2],0)+d*d
					break
	if NODES<BUDGET:TT[k]=(d,bst,fl,bm)
	return bst
def post(p,d):
	r=R.Request(U+p,j.dumps(d).encode())
	with R.urlopen(r,timeout=30)as x:return j.loads(x.read())
def main():
	global NODES,BUDGET
	u=0;mm=0
	try:
		while True:
			g=post("/game",{})
			if g["status"]=="done":break
			gn=g["game"]
			while g["status"]=="your_move":
				ps=g["position"].split();b=[".bBwW".find(c)for c in ps[0]];s=ps[1]!='b';q=int(ps[2])
				pc=sum(map(bool,b))
				dn=max(1,556-gn*22-mm)
				bu=max(5000,min(50000,(12e6-u)//dn))
				if pc<=10:bu=min(75000,bu*2)
				NODES=0;BUDGET=bu
				ms=gen(b,s)
				if not ms:break
				if len(ms)==1:mv=ms[0]
				else:
					ms=order_moves(ms,None,0,b)
					mv=ms[0]
					for d in range(1,40):
						a=-10**6;cur=None
						for m in ms:
							nb=apply_move(b,m)
							nq=0 if m[2]else q+1
							sc=-negamax(nb,1-s,d-1,-10**6,-a,1,nq)
							if NODES>=BUDGET:break
							if sc>a:a=sc;cur=m
						if NODES>=BUDGET:break
						if cur:mv=cur;ms=[mv]+[m for m in ms if m!=mv]
				u+=NODES
				ms="".join("abcdefgh"[(x&3)*2+((x>>2)&1)]+str((x>>2)+1)for x in mv[5])
				g=post("/move",{"game":gn,"move":ms})
				mm+=1
				if g["status"]!="your_move":
					if g["status"]=="done":return
					break
	except Exception as e:print(e);exit(1)
main()
