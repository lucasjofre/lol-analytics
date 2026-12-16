import os
from pathlib import Path
os.chdir(Path(os.environ.get('ROFL_DIR', Path(__file__).parent/'dados')))
import csv,collections,json,struct,math
C=collections.Counter
def read_csv(name):return list(csv.DictReader(open(name+'.csv',encoding='utf-8-sig'),delimiter=';'))
attrs=read_csv('atributos');d=read_csv('dano')
ps=json.load(open('match.json'))['info']['participants']
fs=json.load(open('timeline.json'))['info']['frames']
names=[p['championName']for p in ps]
import bisect,statistics
err=[]
with open('validacao-atributos.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['ms_api','ms_replay','campeao','vida_api','vida_replay','vida_max_api','vida_max_replay','recurso_api','recurso_replay','max_api','max_replay'])
 for j,name in enumerate(names):
  q=[r for r in attrs if r['campeao']==name]
  times=[int(r['ms'])for r in q]
  for frame in fs:
   ms=frame['timestamp']; cs=frame['participantFrames'][str(j+1)]['championStats']
   r=q[bisect.bisect_right(times,ms)-1]
   pairs=[(cs[k],float(r[u])) for k,u in zip(['health','healthMax','power','powerMax'],['vida','vida_max','recurso','recurso_max'])]
   err.append([abs(x-y) for x,y in pairs])
   w.writerow([ms,r['ms'],name,*[u for pair in pairs for u in pair]])
print([(sum(x<1 for x in q),round(max(q),2))for q in zip(*err)])
with open('validacao-dano.csv','w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,delimiter=';');w.writerow(['campeao','metrica','replay','api','diferenca'])
 for j,name in enumerate(names):
  for kind,field in [('fisico','physical'),('magico','magic'),('verdadeiro','true')]:
   for metric,actor in [('DamageDealtToChampions','origem'),('DamageTaken','alvo')]:
    val=sum(float(x['dano']) for x in d if x['dano'] and x['tipo']==kind and x[actor]==name and x['alvo'])
    ref=ps[j][field+metric]
    w.writerow([name,field+metric,val,ref,val-ref])
    assert abs(val-ref)<1
print('total',len(attrs),len(d),C((bool(r['origem']),bool(r['alvo']),bool(r['efeito']),bool(r['dano']))for r in d))
print('shield',sum(float(r['delta_escudo'])>0 for r in attrs),sum(float(r['delta_especial'])>0 for r in attrs))
print('elise',C(x['efeito']for x in d if x['origem']=='Elise'))
print([(r['ms'],r['campeao'],r['escudo'])for r in attrs if r['campeao']=='Elise'and float(r['escudo'])>0][:4])
