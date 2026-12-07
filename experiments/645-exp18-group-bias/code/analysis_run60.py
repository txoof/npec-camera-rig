import sys,csv,sqlite3,math,random,io
import os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import roi,numpy as np
from scipy import stats
from PIL import Image,ImageDraw
W='/home/txoof/temp.nobackup/exp18-group-bias-work/'
A=W+'analysis/'
out=io.StringIO()
def P(*a):
    s=' '.join(str(x) for x in a); print(s); out.write(s+'\n')
db=sqlite3.connect('file:/home/txoof/temp.nobackup/444-reprocess-app/rig.db?mode=ro',uri=True)
key=list(csv.DictReader(open(W+'package/key.csv')))+list(csv.DictReader(open(W+'package/key2.csv')))
ROID=lambda lab: A+('rois_gb/' if int(lab[2:])<=38 else 'rois_gb2/')
IMGD=lambda lab: W+'package/'+('exp18-group-bias-outlines' if int(lab[2:])<=38 else 'exp18-group-bias-outlines-2')+'/images/'
treat=list(csv.DictReader(open(W+'package/treatment.csv')))
csvarea={r['Label']:int(r['Area']) for f in ['batch1_results.csv','batch2_results.csv'] for r in csv.DictReader(open(A+f))}
plants=[]
P('== sanity ==')
P('gb ROI files:',len(key),'keys; csv rows',len(csvarea))
for k in key:
    lab=k['blind_file'][:-4]
    parts,kind=roi.polys(ROID(lab)+lab+'.roi')
    a=roi.area(ROID(lab)+lab+'.roi')[0]
    d=abs(a-csvarea[lab])/csvarea[lab]
    xs=[p[0] for q in parts for p in q]; ys=[p[1] for q in parts for p in q]
    w,h=[int(v) for v in k['crop_size'].split('x')]
    cxr=(min(xs)+max(xs))/2; cyr=(min(ys)+max(ys))/2
    off=math.hypot(cxr-w/2,cyr-h/2)
    plants.append(dict(label=lab,group=k['group'],tray=int(k['tray']),cell=k['cell'],cid=int(k['capture_id']),hand=a,csvd=d,off=off,w=w,h=h,minx=min(xs),maxx=max(xs),miny=min(ys),maxy=max(ys),src='gb',holds=k['holds'],kind=kind))
# CC
bk=list(csv.DictReader(open('/home/txoof/temp.nobackup/npec-camera-rig/experiments/round3-helios/crops/blind_key.csv')))
ccmap={(5,'C3'):'+C',(1,'C3'):'-C',(3,'B2'):'Gld12',(4,'C3'):'Gld12'}
cap={5:32285,2:32285,6:32285,1:32300,3:32300,4:32300,7:32300}
pil={}
for r in csv.DictReader(open(W+'pilot/results.csv')):
    pil[(r['date'],int(r['tray']),r['cell'])]=r
for r in bk:
    t=(int(r['tray_tag']),r['cell'])
    if r['camera']=='rig' and t in ccmap:
        lab=r['blind_file'][:-4]
        a=roi.area(A+'cc/r/'+lab+'.roi')[0]
        pr=pil[('2026-11-12 before',t[0],t[1])]
        P('CC',lab,t,ccmap[t],'hand recomputed',a,'pilot hand',pr['hand_area'],'match' if a==int(pr['hand_area']) else 'MISMATCH','capture',pr['capture_id'])
        plants.append(dict(label='cc_'+lab,group=ccmap[t],tray=t[0],cell=t[1],cid=int(pr['capture_id']),hand=a,csvd=0,off=float('nan'),src='cc',holds='plant'))
# treatment check
tm={(int(r['Tray_number']),r['Position']):r for r in treat}
for p in plants:
    t=tm.get((p['tray'],p['cell']))
    soil=t['Soil'] if t else None
    ok=t is not None and t['Nutrients']=='C' and t['Bacteria']=='C' and soil==p['group']
    if p['src']=='cc': P('treatment map',p['label'],p['tray'],p['cell'],'->',soil,t and t['Nutrients'],t and t['Bacteria'],'assigned',p['group'])
    if not ok: P('treatment-map differs',p['label'],p['group'],soil,t and t['Nutrients'],t and t['Bacteria'])
    if p['cid']!=cap[p['tray']]: P('capture differs from the 12 Nov before-photo map',p['label'],p['tray'],p['cid'],cap[p['tray']])
P('gb ROI vs CSV area max rel diff %.4f%%'%(100*max(p['csvd'] for p in plants)))
P('gb ROI offset from crop centre (px): max %.1f, mean %.1f; crop sizes ~%d'%(max(p['off'] for p in plants if p['src']=='gb'),np.mean([p['off'] for p in plants if p['src']=='gb']),484))
for p in plants:
    if p['src']=='gb' and (p['minx']<0 or p['miny']<0 or p['maxx']>p['w'] or p['maxy']>p['h']): P('ROI outside crop',p['label'])
    if p['src']=='gb' and p['off']>0.25*p['w']: P('ROI centre >25% crop width from crop centre:',p['label'],round(p['off']))
P('non-plant holds:',[p['label'] for p in plants if p['holds']!='plant'])
excl=[]
use=[]
for p in plants:
    q=db.execute("select grown_plant_px,plant_px,grown_over_other_cells,centre_x_px,centre_y_px,holds from cell_reading where capture_id=? and tray_id=? and cell=?",(p['cid'],p['tray'],p['cell'])).fetchall()
    if len(q)!=1 or q[0][0] is None:
        P('NO cell_reading / grown for',p['label'],len(q)); excl.append(p['label']); continue
    g,f,ov,cx,cy,h=q[0]
    p.update(grown=g,fixed=f,ov=ov,dist=math.hypot(cx-4576,cy-3472),rg=g/p['hand'],rf=f/p['hand'])
    use.append(p)
# key plant_px_in_db consistency
kd={k['blind_file'][:-4]:int(k['plant_px_in_db']) for k in key}
bad=[p['label'] for p in use if p['src']=='gb' and p['fixed']!=kd[p['label']]]
P('fixed plant_px differs from key plant_px_in_db:',bad)
P('N used',len(use),'excluded',excl)
P('runs_off_frame flags:',[k['blind_file'] for k in key if k['runs_off_frame']!='0'])
P('notes: none returned with batch 1 or batch 2; no crop flagged unoutlinable')
P('r_grown outside 0.5-1.2:',[(p['label'],p['group'],p['tray'],p['cell'],round(p['rg'],3)) for p in use if not .5<=p['rg']<=1.2])
P('r_fixed outside 0.5-1.2:',[(p['label'],p['group'],round(p['rf'],3)) for p in use if not .5<=p['rf']<=1.2])
P('r_grown range %.3f..%.3f'%(min(p['rg'] for p in use),max(p['rg'] for p in use)))
G=['+C','-C','Fl43','Fl55','Gld12','Ze96']
with open(A+'results_60.csv','w',newline='') as f:
    w=csv.writer(f);w.writerow('label group tray cell capture_id hand_px grown_px fixed_px r_grown r_fixed dist_centre_px grown_over_other_cells'.split())
    for p in use: w.writerow([p['label'],p['group'],p['tray'],p['cell'],p['cid'],p['hand'],p['grown'],p['fixed'],p['rg'],p['rf'],p['dist'],p['ov']])
grp=np.array([p['group'] for p in use])
def analysis(key_,name):
    r=np.array([p[key_] for p in use]);y=np.log(r)
    P('\n=====',name,'=====')
    P('group n mean_r d_g%% lo%% hi%% welch_p verdict')
    alpha=0.05/6
    res={}
    for g in G:
        a=y[grp==g];b=y[grp!=g]
        d=a.mean()-b.mean()
        va,vb=a.var(ddof=1)/len(a),b.var(ddof=1)/len(b);se=math.sqrt(va+vb)
        df=(va+vb)**2/(va**2/(len(a)-1)+vb**2/(len(b)-1))
        tc=stats.t.ppf(1-alpha/2,df)
        lo,hi=d-tc*se,d+tc*se
        p=stats.ttest_ind(a,b,equal_var=False).pvalue
        if lo>0 or hi<0: v='bias detected'
        elif lo>math.log(.9) and hi<math.log(1.1): v='ruled out above 10%'
        else: v='undecided'
        P('%-6s %d %.4f %+.2f %+.2f %+.2f p=%.4f %s (df %.1f, t %.2f)'%(g,len(a),r[grp==g].mean(),100*(math.exp(d)-1),100*(math.exp(lo)-1),100*(math.exp(hi)-1),p,v,df,tc))
    groups=[y[grp==g] for g in G]
    P('ANOVA p=%.4f F=%.3f'%(stats.f_oneway(*groups).pvalue,stats.f_oneway(*groups).statistic),' KW p=%.4f H=%.3f'%(stats.kruskal(*groups).pvalue,stats.kruskal(*groups).statistic))
    return r,y
rg,yg=analysis('rg','PRIMARY: grown_plant_px / hand')
# per-group group mean r
hand=np.array([p['hand'] for p in use],float);gr=np.array([p['grown'] for p in use],float);fx=np.array([p['fixed'] for p in use],float)
rng=np.random.default_rng(1)
def pair(num,name):
    P('\n== pairwise gap ratio',name,'(app ratio of group means / hand ratio of group means) ==')
    idx={g:np.where(grp==g)[0] for g in G}
    for i in range(6):
        for j in range(i+1,6):
            gi,gj=G[i],G[j]
            f=lambda a,b:(num[a].mean()/num[b].mean())/(hand[a].mean()/hand[b].mean())
            est=f(idx[gi],idx[gj]); bs=[]
            for _ in range(10000):
                a=rng.choice(idx[gi],len(idx[gi]));b=rng.choice(idx[gj],len(idx[gj]))
                bs.append(f(a,b))
            lo,hi=np.percentile(bs,[2.5,97.5])
            P('%s / %s: %.3f  [%.3f, %.3f]  hand ratio %.3f app ratio %.3f %s'%(gi,gj,est,lo,hi,hand[idx[gi]].mean()/hand[idx[gj]].mean(),num[idx[gi]].mean()/num[idx[gj]].mean(),'' if lo<=1<=hi else 'range excludes 1'))
pair(gr,'grown')
rf,yf=analysis('rf','FIXED CUTOFF plant_px / hand')
# size model
def sizemodel(y,name):
    P('\n== size model',name,': y ~ group (cell means) + ln(hand_px) ==')
    lh=np.log(hand);Xm=np.column_stack([(grp==g).astype(float) for g in G]+[lh-lh.mean()])
    beta,res,rk,_=np.linalg.lstsq(Xm,y,rcond=None)
    resid=y-Xm@beta;dfres=len(y)-Xm.shape[1];s2=resid@resid/dfres
    cov=s2*np.linalg.inv(Xm.T@Xm);se=np.sqrt(np.diag(cov))
    gm=beta[:6].mean()
    for i,g in enumerate(G): P('  %-6s adj mean ln r %.4f (r %.3f) minus equal-weight overall: %+.2f%%'%(g,beta[i],math.exp(beta[i]),100*(math.exp(beta[i]-gm)-1)))
    P('  ln(hand_px) slope %.4f  se %.4f  t %.2f  p %.4f'%(beta[6],se[6],beta[6]/se[6],2*stats.t.sf(abs(beta[6]/se[6]),dfres)))
    # F test group effect given size
    X0=np.column_stack([np.ones(len(y)),lh-lh.mean()]);b0=np.linalg.lstsq(X0,y,rcond=None)[0];r0=y-X0@b0
    F=((r0@r0-resid@resid)/5)/s2;P('  group effect given size: F(5,%d)=%.3f p=%.4f'%(dfres,F,stats.f.sf(F,5,dfres)))
    # raw group effect no size
    X1=np.column_stack([(grp==g).astype(float) for g in G]);b1=np.linalg.lstsq(X1,y,rcond=None)[0];r1=y-X1@b1
    Fn=((y-y.mean())@(y-y.mean())-r1@r1)/5/(r1@r1/(len(y)-6));P('  group effect without size: F=%.3f p=%.4f'%(Fn,stats.f.sf(Fn,5,len(y)-6)))
    P('  corr(ln hand, y) = %.3f'%np.corrcoef(lh,y)[0,1])
sizemodel(yg,'grown');sizemodel(yf,'fixed')
P('\n== per group: mean hand_px, distance from centre, over_other_cells ==')
dist=np.array([p['dist'] for p in use]);ov=np.array([p['ov'] for p in use])
for g in G:
    m=grp==g;P('%-6s hand mean %.0f  dist mean %.0f (min %.0f max %.0f)  grown_over_other_cells>0: %d / %d'%(g,hand[m].mean(),dist[m].mean(),dist[m].min(),dist[m].max(),(ov[m]>0).sum(),m.sum()))
P('total over_other_cells>0:',int((ov>0).sum()), [p['label'] for p in use if p['ov']])
P('dist ANOVA p=%.4f'%stats.f_oneway(*[dist[grp==g] for g in G]).pvalue)
P('corr(dist, ln r_grown)=%.3f'%np.corrcoef(dist,yg)[0,1])
P('\n== fixed cutoff per-group means ==')
for g in G: P('%-6s mean r_fixed %.3f  mean r_grown %.3f'%(g,rf[grp==g].mean(),rg[grp==g].mean()))
open(A+'stats_60.txt','w').write(out.getvalue())
# figure
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
fig,axs=plt.subplots(1,2,figsize=(13,5.5),sharey=False)
for ax,(r,ttl) in zip(axs,[(rg,'App grown area / hand outline'),(rf,'Fixed green cutoff area / hand outline')]):
    for i,g in enumerate(G):
        v=r[grp==g];x=i+np.linspace(-.15,.15,len(v))
        ax.scatter(x,v,s=28,color='#4C78A8',alpha=.8,zorder=3)
        m=v.mean();se=v.std(ddof=1)/math.sqrt(len(v));tc=stats.t.ppf(1-0.05/12,len(v)-1)
        ax.errorbar(i+.3,m,yerr=tc*se,fmt='o',color='#E45756',capsize=5,zorder=4)
    ax.axhline(1,color='gray',ls='--',lw=1);ax.set_xticks(range(6));ax.set_xticklabels(['+C','-C','Fl43','Fl55','Gld12','Ze96'])
    ax.set_xlabel('Treatment group');ax.set_ylabel('Ratio: app area / hand outline area (1 = same)');ax.set_title(ttl)
fig.suptitle('Exp 18, 12 Nov photos, 60 plants (10 per group). Blue dots: one plant each. Red: group mean with 99.17% range',fontsize=10)
import os;os.makedirs('/home/txoof/temp.nobackup/scratch/exp18-group-bias',exist_ok=True)
fig.tight_layout();fig.savefig(A+'bias_by_group_60_two_panel.png',dpi=110)  # working figure; figure 61 is figure61.py
# overlays
random.seed(1)
gbs=[p for p in plants if p['src']=='gb'];ch=random.sample(gbs,3)
for p in ch:
    im=Image.open(IMGD(p['label'])+p['label']+'.png').convert('RGB')
    d=ImageDraw.Draw(im)
    parts,_=roi.polys(ROID(p['label'])+p['label']+'.roi')
    for q in parts: d.line(list(q)+[q[0]],fill=(255,0,255),width=2)
    P('overlay',p['label'],p['group'],im.size)
    im.save('/home/txoof/temp.nobackup/scratch/exp18-group-bias/outline_check60_%s.png'%p['label'])
open(A+'stats_60.txt','w').write(out.getvalue())
