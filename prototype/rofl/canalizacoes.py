"""Canalizacoes e verificacao contra os dados publicados."""
import csv
import json
import struct
import os
from pathlib import Path

root = Path(os.environ.get('ROFL_DIR', Path(__file__).parent/'dados'))
src = (Path(__file__).parent.parent/'replay-elise.js').read_text(encoding='utf8').splitlines()
channels = json.loads(next(l for l in src if l.startswith('const eliseChannels=')).split('=',1)[1])
with (root/'rotas.csv').open(encoding='utf-8-sig') as f:
    routes = list(csv.reader(f,delimiter=';'))[1:]
names = [r[1] for r in routes[:10]]
base = [(int(t),names.index(name)) for t,name,_,flag,points in routes
        if flag=='1' and points in ('[[394, 462]]','[[14340, 14390]]')]
raw = (root/'blocos.bin').read_bytes()
pending = {}
rows = []
for kind,_,ms,_,_,op,net,pos,size in struct.iter_unpack('<9I',(root/'indice.u32').read_bytes()):
    j = net-0x40000151
    if kind!=1 or op!=181 or not 0<=j<10:
        continue
    data = raw[pos:pos+size]
    if data!=b'\x60':
        if j in pending:
            assert pending[j][0]==ms
        pending[j] = ms,data[1:5].hex()
        continue
    start,code = pending.pop(j)
    tp = code in ('2e821367','09d0a940','ba185c06')
    returned = any(i==j and 0<=t-ms<=150 for t,i in base)
    label = 'TP' if tp else 'recall' if returned else 'cancelado'
    published, = [c for c in channels[j] if c[:2]==[start/1000,ms/1000]]
    assert (len(published)==5)==tp
    if tp:
        import ast
        target = next(ast.literal_eval(r[4])[0] for r in routes if r[1]==names[j] and int(r[0])>=ms)
        assert published[3:]==target
    rows.append([start,ms,names[j],label,code])
assert not pending and len(rows)==sum(map(len,channels))==160
with (root/'canalizacoes.csv').open('w',encoding='utf-8-sig',newline='') as f:
    writer = csv.writer(f,delimiter=';')
    writer.writerow(['inicio_ms','fim_ms','campeao','tipo','assinatura'])
    writer.writerows(sorted(rows))
print({k:sum(r[3]==k for r in rows) for k in ('TP','recall','cancelado')})
