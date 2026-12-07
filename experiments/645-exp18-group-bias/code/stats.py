import csv,numpy as np,math

def _betacf(a,b,x):
    qab=a+b;qap=a+1;qam=a-1;c=1;d=1-qab*x/qap
    d=1/d if abs(d)>1e-30 else 1e30;h=d
    for m in range(1,200):
        m2=2*m;aa=m*(b-m)*x/((qam+m2)*(a+m2));d=1+aa*d;c=1+aa/c
        d=1/(d if abs(d)>1e-30 else 1e-30);c=c if abs(c)>1e-30 else 1e-30;h*=d*c
        aa=-(a+m)*(qab+m)*x/((a+m2)*(qap+m2));d=1+aa*d;c=1+aa/c
        d=1/(d if abs(d)>1e-30 else 1e-30);c=c if abs(c)>1e-30 else 1e-30;de=d*c;h*=de
        if abs(de-1)<1e-10:break
    return h
def ibeta(a,b,x):
    if x<=0:return 0.
    if x>=1:return 1.
    bt=math.exp(math.lgamma(a+b)-math.lgamma(a)-math.lgamma(b)+a*math.log(x)+b*math.log(1-x))
    return bt*_betacf(a,b,x)/a if x<(a+1)/(a+b+2) else 1-bt*_betacf(b,a,1-x)/b
def tp(t,df): return ibeta(df/2,0.5,df/(df+t*t))
class S:
    class _L:pass
    @staticmethod
    def linregress(x,y):
        x=np.asarray(x);y=np.asarray(y);n=len(x);sl=np.cov(x,y,ddof=1)[0,1]/x.var(ddof=1)
        rr=np.corrcoef(x,y)[0,1];t=rr*math.sqrt((n-2)/(1-rr*rr));o=S._L();o.slope=sl;o.pvalue=tp(t,n-2);return o
    @staticmethod
    def ttest_ind(a,b,equal_var=False):
        va=a.var(ddof=1)/len(a);vb=b.var(ddof=1)/len(b);t=(a.mean()-b.mean())/math.sqrt(va+vb)
        df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1));o=S._L();o.pvalue=tp(t,df);return o
rows=[r for r in csv.DictReader(open('results.csv')) if r['benchmark']=='0']
import sqlite3
db=sqlite3.connect('file:/home/txoof/temp.nobackup/444-reprocess-app/rig.db?mode=ro',uri=True)
print(db.execute('select id,taken_at from capture where id in (32319,32320,32330)').fetchall())
def st(name,rs):
    r=np.array([float(x['r']) for x in rs]);h=np.array([float(x['hand_area']) for x in rs])
    print(name,'n',len(r),'mean r %.4f'%r.mean(),'median %.4f'%np.median(r),'s%% %.2f'%(100*r.std(ddof=1)/r.mean()),'SD r %.4f'%r.std(ddof=1),'SD ln r %.4f'%np.log(r).std(ddof=1),'min %.3f max %.3f'%(r.min(),r.max()))
    if len(r)>3:
        print('  corr(r,hand) %.3f'%np.corrcoef(r,h)[0,1],'corr(ln r,ln hand) %.3f'%np.corrcoef(np.log(r),np.log(h))[0,1],'slope r per 1000px %.4f'%(S.linregress(h,r).slope*1000),'p %.3f'%S.linregress(h,r).pvalue)
sets={k:[x for x in rows if x['date']==k] for k in ['2026-11-06','2026-11-12 before','2026-11-12 after']}
for k,v in sets.items(): st(k,v)
p=sets['2026-11-12 before']+sets['2026-11-12 after']; st('12Nov pooled',p)
st('all 3',rows)
print('12 Nov r vs hand:')
for x in sorted(p,key=lambda x:float(x['hand_area'])): print(x['date'][11:],x['tray'],x['cell'],x['hand_area'],round(float(x['r']),3))
# same plant before/after? 
rs=np.array([float(x['r']) for x in p]); s=rs.std(ddof=1)/rs.mean()
sl=np.log(rs).std(ddof=1)
for lab,s_ in [('s% CV',s),('SD ln',sl)]:
    n=math.ceil(1.2*(3.48*s_/0.10)**2); print(lab,s_,'n=',n)
rng=np.random.default_rng(1)
def sim(n,draw,reps=5000):
    hit=0
    for _ in range(reps):
        g=draw(6*n).reshape(6,n); g[0]*=1.10
        a=g[0];b=g[1:].ravel()
        p_=S.ttest_ind(a,b,equal_var=False).pvalue
        hit+= p_<0.05/6
    return hit/reps
for n in (4,6,8,10):
    print(n,'normal(1,s)',sim(n,lambda k:rng.normal(1,s,k)),'resample (r/mean)',sim(n,lambda k:rng.choice(rs/rs.mean(),k)))
