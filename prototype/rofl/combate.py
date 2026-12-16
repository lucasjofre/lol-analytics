"""Atributos e dano de Elise, versão 16.24.846.9498."""
import argparse
import csv
import json
import os
from pathlib import Path
import struct
import time

import pyarrow as pa

out = Path(os.environ.get('ROFL_DIR', Path(__file__).parent/'dados'))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ao-vivo', action='store_true', help='NDJSON em tempo de reprodução')
parser.add_argument('--inicio', type=float, default=0, help='segundo inicial')
parser.add_argument('--fim', type=float, default=2552.977, help='segundo final')
parser.add_argument('--arquivo', type=Path, default=Path(os.environ.get('ROFL_ARQUIVO', out/'partida.rofl')))
args = parser.parse_args()
if (not args.ao_vivo and (args.inicio or args.fim != 2552.977)):
    parser.error('Use --ao-vivo para selecionar um trecho sem substituir os CSV completos.')
if not 0 <= args.inicio < args.fim <= 2552.977:
    parser.error('Verifique o intervalo de tempo.')
b = args.arquivo.read_bytes()
n = int.from_bytes(b[-4:], 'little')
meta = json.loads(b[-4-n:-4])
names = [x['SKIN'] for x in json.loads(meta['statsJson'])]
if b[15:29] != b'16.24.846.9498' or meta['gameLength'] != 2552977 or names != 'Ambessa Elise Ahri Teemo Karma Mordekaiser Quinn Ezreal Samira Leona'.split():
    parser.error('As assinaturas e os IDs foram validados apenas nesta partida.')

def packets():
    i = 29
    while i < len(b)-n-260:
        _, _, kind, size, compressed, _ = struct.unpack_from('<IIBIIB', b, i)
        i += 18
        raw = b[i:i+(compressed or size)]
        i += len(raw)
        if kind != 1:
            continue
        data = pa.decompress(raw, size, 'zstd', asbytes=True) if compressed else raw
        pos = net = op = 0
        seconds = 0.
        while pos < len(data):
            flags = data[pos]
            pos += 1
            if flags & 128:
                seconds += data[pos]/1000
                pos += 1
            else:
                seconds = struct.unpack_from('<f', data, pos)[0]
                pos += 4
            pos += 4
            width = 1 if flags & 16 else 4
            length = int.from_bytes(data[pos:pos+width], 'little')
            pos += width
            if not flags & 64:
                op = struct.unpack_from('<H', data, pos)[0]
                pos += 2
            if flags & 32:
                net = (net + struct.unpack_from('b', data, pos)[0]) % 2**32
                pos += 1
            else:
                net = struct.unpack_from('<I', data, pos)[0]
                pos += 4
            if op in (693,1268):
                yield round(seconds*1000), op, net, data[pos:pos+length]
            pos += length
        assert pos == len(data)
    yield 2552978, None, None, None

H = 0x40000151
# Tabelas inversas recuperadas com IDs de unidades e variações de vida.
rep = bytes.fromhex("""
ad9d9585edddd5c58dbdb5a5cdfdf5e5ae9e9686eeded6c68ebeb6a6cefef6e6
2d1d15056d5d55450d3d35254d7d75652e1e16066e5e56460e3e36264e7e7666
91819989d1c1d9c9b1a1b9a9f1e1f9e992829a8ad2c2dacab2a2baaaf2e2faea
1101190951415949312139297161796912021a0a52425a4a32223a2a72627a6a
af9f9787efdfd7c78fbfb7a7cffff7e790809888d0c0d8c8b0a0b8a8f0e0f8e8
2f1f17076f5f57470f3f37274f7f776710001808504058483020382870607868
93839b8bd3c3dbcbb3a3bbabf3e3fbeb94849c8cd4c4dcccb4a4bcacf4e4fcec
13031b0b53435b4b33233b2b73637b6b14041c0c54445c4c34243c2c74647c6c
""")
damage_table = bytes.fromhex("""
d5d45554d1d05150c7c64746c3c24342c5c44544c1c04140cfce4f4ecbca4b4a
cdcc4d4cc9c84948bfbe3f3ebbbA3b3abdbc3d3cb9b83938d7d65756d3d25352
34b5b43130b1b02726a7a62322a3a22524a5a42120a1a02f2eafae2b2aabaa2d
2cadac2928a9a81f1e9f9e1b1a9b9a1d1c9d9c191899983736b7b63332b3b235
f47574f1f07170e7e66766e3e26362e5e46564e1e06160efee6f6eebea6b6aed
ec6d6ce9e86968dfde5f5edbda5b5adddc5d5cd9d85958f7f67776f3f27372f5
14959411109190070687860302838205048584010081800f0e8f8e0b0a8b8a0d
0c8d8c09088988fffe7f7efbfa7b7afdFc7d7cf9f87978171697961312939215
""")
assert len(set(rep)) == len(set(damage_table)) == 256
sources = bytes.fromhex('0e0f0df0f6f7f5040a0b')
types = {19:'fisico',20:'magico',22:'verdadeiro'}

def records(data):
    x = data.translate(rep)
    for k in (9,10,8):
        length = x[k]
        j = k+1
        if length & 128:
            length = (length&127)+128*x[j]
            j += 1
        if len(x)-j-length not in (0,1):
            continue
        v = x[j:j+length]
        v = v[::2]+v[1::2][::-1]
        rows = []
        pos = 0
        while pos+5 <= length:
            flags, net = struct.unpack_from('<BI',v,pos)
            if not 0x40000000 <= net < 0x41000000:
                break
            pos += 5
            for g in range(8):
                if flags >> g & 1:
                    if pos+5 > length:
                        pos = length+1
                        break
                    mask, size = struct.unpack_from('<IB',v,pos)
                    pos += 5
                    if g == 5 and H <= net < H+10:
                        rows.append((net-H, mask, v[pos:pos+size]))
                    pos += size
        if pos == length:
            return rows
    raise ValueError('Bloco 693 sem enquadramento válido')

def update(values, mask, v):
    j = 0
    for bit in range(17):
        if not (mask >> bit & 1):
            continue
        if bit == 10:
            while v[j]&128:
                j += 1
            j += 1
        elif v[j] == 255:
            values[bit] = 0
            j += 1
        else:
            j += v[j] == 254
            values[bit] = struct.unpack_from('<f',v,j)[0]
            j += 4
    if mask < 1<<17:
        assert j == len(v)

def source(x):
    return sources.index(x[4]) if x[5]==47 and x[4] in sources else -1

def amount(x):
    if x[2]>=192:
        return 1.
    if x[-4] in (0x16,0x17,0x0f,0x0e,0x2a,0x2b,0x13,0x12,0x0b):
        return struct.unpack('>f',x[-4:].translate(damage_table))[0]
    if x[2]>>6==1 and x[-1] in (0xd6,0x9e):
        return 2.
    return None
# Assinaturas do 1268 associadas ao histórico de dano e às conjurações nesta partida.
effects = {
    'deb6cb28':'Ignite', 'd2eeda74':'Queimadura',
    '42a255c1':'Companheiro da selva', '3eeb6dd9':'Companheiro da selva',
    '82efcb73':'Cria da Elise (inferido)', '9a794724':'Smite',
    '2adab264':'Q fortalecida, explosão (inferido)', '92ea3748':'Redirecionamento para Leona (inferido)',
    '5e7a1280':'Passiva da Samira (inferido)', 'daee0ee5':'Passiva da Samira (inferido)',
    'daae9edd':'Smite', '1a2a23e8':'Item 3152', 'bf76af5c':'Hextech Gunblade',
}
for name, codes in {
    'Ataque básico':'c2a27a80 835269e9 66b77945 43fbaf91 a675c7e5 43af9a35 035ea6d5 c3fb4e77 039f067f 277a0658 9aafff4c 2761877b 825daff1',
    'Ataque da Ambessa (inferido)':'a64a4715 aa4a4715 835a6620 65cb0e4c',
    'Ataque crítico':'c3ff3b95 c3faf6ad',
    'Ataque humano':'e3fa43c4 e7fa43c4 03c7936b',
    'Ataque aranha':'835936d5 e6cfefd1',
    'Passiva':'59a7d667 9afa2657 9a83c68c 1fd27d50 1aaf464d 9b127d15 9bda5135',
    'Q humana':'6aaaefbd', 'Q aranha':'5d0fff04', 'W humana':'52aaefbd',
    'Q':'2bef0254 27ef0254 6927b263 eb8ef238 1aaf75bc abfece24 ab862e3c ab2fe70d 2baaae7c 034e564c',
    'W':'51b726bc dad3c9d6 5e2a8ba8 932fe70d 13aaae7c 65665a63',
    'E':'1bb326bc dbe29f20 9b8ef238 5a4bf260 5a862e3c 9b4e5dbc 59aeae7c 5a0f8aed',
    'R':'65b726bc 1aea9f20 e78ef238 2ad39378 1b55aa45 a72fe70d 59e60ee5 dbee9215',
}.items():
    for code in codes.split():
        effects[code] = name
start, end = round(args.inicio*1000), round(args.fim*1000)
fields = ['ms','campeao','vida','vida_max','recurso','recurso_max','escudo','escudo_especial','delta_escudo','delta_especial','campo_7','campo_8']
damage_fields = ['ms','origem','alvo','id_alvo','tipo','dano','efeito','assinatura','codigo_origem','pacote']
if not args.ao_vivo:
    outputs = {}
    writers = {}
    for key,cols in [('atributos',fields),('dano',damage_fields)]:
        outputs[key] = (out/(key+'.csv')).open('w',encoding='utf-8-sig',newline='')
        writers[key] = csv.writer(outputs[key],delimiter=';')
        writers[key].writerow(cols)

states = [[0]*17 for _ in names]
clock = None
for ms, op, net, x in packets():
    if ms > end:
        break
    events = []
    if args.ao_vivo and ms >= start and clock is None:
        clock = time.perf_counter()
        if start:
            for player, v in enumerate(states):
                events.append(('atributos',[start,names[player],v[0],v[1],v[15],v[16],v[3],v[5],0,0,v[7],v[8]]))
    if op == 693:
        for player, mask, data in records(x):
            v = states[player]
            old, special = v[3],v[5]
            update(v,mask,data)
            if ms >= start and mask & 0x181ab:
                events.append(('atributos',[ms,names[player],v[0],v[1],v[15],v[16],v[3],v[5],v[3]-old,v[5]-special,v[7],v[8]]))
    elif op == 1268 and ms >= start:
        player = source(x)
        target = net-H
        if player < 0 and not 0 <= target < 10:
            continue
        # Apenas os campeões têm a origem de dois bytes mapeada.
        key = ''
        if player >= 0:
            k = 6 + (1 if net < 0x40000080 else 2 if net < 0x40004000 else 3)
            if x[k] not in (0xd6,0xc6,0x9e,0xce):
                key = x[k:k+4].hex()
        label = effects.get(key,'')
        if key == '65e3d79c' and player in (1,6) and net >= H:
            label = 'Smite'
        origin = names[player] if player >= 0 else ''
        victim = names[target] if 0 <= target < 10 else ''
        events.append(('dano',[ms,origin,victim,hex(net),types[x[0]>>3],amount(x),label,key,x[4:6].hex(),x.hex()]))
    for kind,row in events:
        if args.ao_vivo:
            wait = clock + (row[0]-start)/1000 - time.perf_counter()
            if wait > 0:
                time.sleep(wait)
            columns = fields if kind == 'atributos' else damage_fields
            print(json.dumps(dict(registro=kind,**dict(zip(columns,row))),separators=(',',':')),flush=True)
        else:
            writers[kind].writerow(row)
if not args.ao_vivo:
    for f in outputs.values():
        f.close()
