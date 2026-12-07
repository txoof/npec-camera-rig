import sys,csv,json,sqlite3,math
sys.path.insert(0,'.')
import roi,numpy as np
X='../x/'
db=sqlite3.connect('file:/home/txoof/temp.nobackup/444-reprocess-app/rig.db?mode=ro',uri=True)
rows=[]
def add(date,photo,cid,tray,cell,hand,mm2px,plant):
    q=db.execute("select plant_px,area_mm2,over_other_cells,centre_x_px,centre_y_px,holds from cell_reading where capture_id=? and tray_id=? and cell=?",(cid,tray,cell)).fetchall()
    if len(q)!=1: print('UNMATCHED',date,tray,cell,cid,len(q)); return
    px,mm,ov,cx,cy,h=q[0]
    rows.append(dict(date=date,photo=photo,capture_id=cid,plant=plant,tray=tray,cell=cell,hand_area=hand,app_area=px,
      r=px/hand,r_mm2_check=mm/(hand*mm2px),over_other_cells=ov,dist_from_centre_px=math.hypot(cx-4576,cy-3472),mm2_per_px=mm2px,benchmark=int(tray==7 and cell=='C3')))
# 6 Nov
m6={(m['tray_tag'],m['cell']):m for m in json.load(open(X+'man6.json'))}
for r in csv.DictReader(open(X+'key6.csv')):
    if r['camera']!='rig': continue
    t=int(r['tray_tag']);c=r['cell']; a=roi.area('rois6/'+r['blind_file'][:-4]+'.roi')[0]
    add('2026-11-06','2026-11-06_092753',23610,t,c,a,float(r['rig_mm2_per_px']),r['blind_file'][:-4])
man12={(m['tray_tag'],m['cell']):m for m in json.load(open(X+'man12.json'))}
for r in csv.DictReader(open(X+'bk12.csv')):
    if r['camera']!='rig': continue
    t=int(r['tray_tag']);c=r['cell'];m=man12[(t,c)]; a=roi.area('roisA/'+r['blind_file'][:-4]+'.roi')[0]
    add('2026-11-12 before',m['rig_source'][:-4].rsplit('_',1)[0],m['rig_capture_id'],t,c,a,float(r['rig_mm2_per_px']),r['blind_file'][:-4])
am={(m['tray_tag'],m['cell']):m for m in json.load(open('after_manifest.json'))}
for r in csv.DictReader(open(X+'bka12.csv')):
    t=int(r['tray_tag']);c=r['cell'];m=am[(t,c)]; a=roi.area('roisA/'+r['blind_file'][:-4]+'.roi')[0]
    add('2026-11-12 after',m['rig_source'][:-4].rsplit('_',1)[0],m['rig_capture_id'],t,c,a,float(r['rig_mm2_per_px']),r['blind_file'][:-4])
w=csv.DictWriter(open('results.csv','w'),fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print(len(rows))
