"""Elise. Gera as duas constantes de visao para replay-elise.js na saida padrao."""
import json
import re
import struct
from collections import defaultdict
import os
from pathlib import Path

folder = Path(os.environ.get('ROFL_DIR', Path(__file__).parent/'dados'))
timeline = json.loads((folder/'timeline.json').read_bytes())['info']
events = [e for f in timeline['frames'] for e in f['events'] if e['type'].startswith('WARD_')]
placed = [e for e in events if e['type'] == 'WARD_PLACED']
killed = [e for e in events if e['type'] == 'WARD_KILL']
tab = bytes((int('792435acbde0f168'[((v-5)%256)//16],16)<<4) + int('02138a9b4657cedf'[(v-5)%16],16) for v in range(256))
inv = bytes(tab.index(v) for v in range(256))
raw = (folder/'blocos.bin').read_bytes()
spawn, stop, coords = {}, {}, {}
sight = defaultdict(list)
route = re.compile(rb'(?=([\x02\x03])\x00(...\x40)(?:\x00\x00\x00\x00|\x00\x00\x20\x43)(.....?))', re.S)
for kind, _, ms, _, _, op, net, pos, size in struct.iter_unpack('<9I', (folder/'indice.u32').read_bytes()):
    if kind != 1 or op not in (1248,1137,666,494,1160):
        continue
    data = raw[pos:pos+size]
    if op == 1248:
        spawn[net] = ms, data[7:11]
    elif op == 1137:
        stop[net] = ms
    elif op == 666:
        for z in route.finditer(data.translate(inv)):
            x, y = struct.unpack_from('<hh', z[3], z[1][0]-2)
            coords.setdefault(int.from_bytes(z[2],'little'), (7358+2*x,7412+2*y))
    elif data in (b'\xc0\x55',b'\xc0\x3a'):
        sight[net,100 if data[1]==85 else 200].append((ms,op==494))

def visible(net, owner):
    intervals = []
    for ms, enters in sight[net,200 if owner<=5 else 100]:
        if enters:
            intervals.append([ms/1000,2553.144])
        elif intervals:
            intervals[-1][1] = ms/1000
    return intervals

# Aprender as assinaturas nos instantes com uma unica criacao.
signatures = defaultdict(set)
for e in placed:
    candidates = [sig for ms,sig in spawn.values() if abs(ms-e['timestamp'])<=3]
    if len(candidates)==1:
        signatures[e['wardType']].add(candidates[0])
wards = []
for e in placed:
    kind, owner = e['wardType'], e['creatorId']
    net, = [i for i,(ms,sig) in spawn.items() if abs(ms-e['timestamp'])<=3 and sig in signatures[kind]]
    start = spawn[net][0]
    end = stop.get(net,2553144)
    killers = [a['killerId'] for a in killed if abs(a['timestamp']-end)<=4 and a['wardType']==kind]
    estimated = net not in coords
    if estimated:
        # Duas sentinelas de controle: objetos coincidentes criados na destruicao.
        points = [coords[i] for i,(ms,_) in spawn.items() if ms==end and i in coords]
        assert kind=='CONTROL_WARD' and len(points)==2 and points[0]==points[1]
        coords[net] = points[0]
    wards.append([start/1000,end/1000,owner,kind,*coords[net],killers[0] if killers else 0,visible(net,owner),estimated])
assert len(wards)==302 and sum(bool(w[6]) for w in wards)==len(killed)==68
for name, values in [('eliseSight',[visible(0x40000150+i,i) for i in range(1,11)]),('eliseWards',wards)]:
    print('const '+name+'='+json.dumps(values,separators=(',',':')))
