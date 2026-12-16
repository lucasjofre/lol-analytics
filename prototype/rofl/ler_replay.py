"""Decodificação offline de Elise, versão 16.24.846.9498."""
import argparse
import csv
import json
import math
import os
from pathlib import Path
import re
import struct
import time

import pyarrow as pa

out = Path(os.environ.get('ROFL_DIR', Path(__file__).parent/'dados'))
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--ao-vivo', action='store_true', help='NDJSON em tempo de reprodução')
parser.add_argument('--inicio', type=float, default=0, help='segundo inicial')
parser.add_argument('--fim', type=float, default=2552.977, help='segundo final')
parser.add_argument('--passo', type=int, default=100, help='intervalo das posições em ms')
parser.add_argument('--arquivo', type=Path, default=Path(os.environ.get('ROFL_ARQUIVO', out/'partida.rofl')))
args = parser.parse_args()
if (not args.ao_vivo and (args.inicio or args.fim != 2552.977)):
    parser.error('Use --ao-vivo para selecionar um trecho sem substituir os CSV completos.')
if args.passo < 1 or not 0 <= args.inicio < args.fim <= 2552.977:
    parser.error('Verifique o intervalo e o passo.')
b = args.arquivo.read_bytes()
n = int.from_bytes(b[-4:], 'little')
meta = json.loads(b[-4-n:-4])
names = [x['SKIN'] for x in json.loads(meta['statsJson'])]
if b[15:29] != b'16.24.846.9498' or meta['gameLength'] != 2552977 or names != 'Ambessa Elise Ahri Teemo Karma Mordekaiser Quinn Ezreal Samira Leona'.split():
    parser.error('As assinaturas e os IDs foram validados apenas nesta partida.')

tab=bytes(((int('792435acbde0f168'[((v-5)%256)//16],16)<<4)+int('02138a9b4657cedf'[(v-5)%16],16)) for v in range(256))
inv=bytes(tab.index(v) for v in range(256))
signatures=[
 'cecb933d e0cb933d 1fc9933d ced2cb93',
 'cfaecd3e e1aecd3e bfaecd3e ced3b0dc',
 'ce13c851 e013c851 1f8fc851 ced213c8',
 'efe40928 02e40928 - cef3e409',
 'ce01f326 d50cd72f 15d60772 ce0cfec8',
 'affcc414 c1fcc414 dffcc414 ceb3fcc4',
 'afda0d1e c1da0d1e dfda0d1e ceb3da0d',
 'af0ef386 c10ef386 df0ef386 ceb30ef3',
 '8faeec5e 21aeec5e deecec5e ce13aeec',
 'f9210616 d2d3df51 dfc6d294 ceffccc0']
slots=[dict(zip(row.split(),'QWER')) for row in signatures]
slots[1].update(d406fd7b='Q',c1db9380='W',dfdb9380='E',ced200c0='R')
targets='81e3 e1e3 c1e3 21e3 01e3 61e3 41e3 a0e3 80e3 e0e3'.split()
forms = dict(zip('cfaecd3e e1aecd3e bfaecd3e ced3b0dc d406fd7b c1db9380 dfdb9380 ced200c0'.split(),
                 ['humana']*3 + ['humana>aranha'] + ['aranha']*3 + ['aranha>humana']))
summoners = {'05c7fe':'Flash','f4cab7':'Ignite','bee61b':'Smite','d2f100':'Smite',
             'feecb4':'Smite','bfd5ab':'Teleport','f5039d':'Teleport','bccbb2':'Heal','d211ab':'Barrier'}
routes = [None] * 10
dead = [False] * 10

def position(pid, ms):
    tt, speed, pts = routes[pid]
    distance = max(0, ms-tt) * speed / 1000
    x, y = pts[0]
    for u, w in pts[1:]:
        length = math.hypot(u-x, w-y)
        if length > distance:
            x += (u-x)*distance/length
            y += (w-y)*distance/length
            break
        distance -= length
        x, y = u, w
    return round(x), round(y), ms-tt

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
            if op == 666 or (0x40000151 <= net <= 0x4000015a and op in (901,1131,1266,1283,197,603)):
                yield round(seconds*1000), op, net-0x40000151, data[pos:pos+length]
            pos += length
        assert pos == len(data)
    yield 2552978, None, None, None

start, end = round(args.inicio*1000), round(args.fim*1000)
clock = None
if not args.ao_vivo:
    files = {}
    for key, header in [('posicoes','ms campeao x y idade_rota_ms morto'),
                        ('rotas','ms campeao velocidade teleporte pontos'),
                        ('acoes','ms campeao tipo detalhe alvo codigo opcode x y idade_rota_ms')]:
        files[key] = (out/(key+'.csv')).open('w', encoding='utf-8-sig', newline='')
        writer = csv.writer(files[key], delimiter=';')
        writer.writerow(header.split())
    writers = {k: csv.writer(f, delimiter=';') for k,f in files.items()}

def emit(key, ms, **values):
    global clock
    if ms < start:
        return
    if args.ao_vivo:
        if clock is None:
            clock = time.perf_counter()
        delay = clock + (ms-start)/1000 - time.perf_counter()
        if delay > 0:
            time.sleep(delay)
        print(json.dumps(dict(ms=ms, registro=key, **values), separators=(',',':')), flush=True)
    else:
        writers[key].writerow([ms, *values.values()])

tick = max(110, start)
pending = None
for ms, op, pid, data in packets():
    while tick < ms and tick <= end:
        points = {}
        for j, name in enumerate(names):
            x, y, age = position(j, tick)
            if args.ao_vivo:
                points[name] = [x,y,age,int(dead[j])]
            else:
                emit('posicoes',tick,campeao=name,x=x,y=y,idade_rota_ms=age,morto=int(dead[j]))
        if args.ao_vivo:
            emit('posicoes',tick,jogadores=points)
        tick += args.passo
    if ms > end:
        break
    if op == 666:
        d = data.translate(inv)
        for match in re.finditer(rb'(.)[\x00\x02]([Q-Z])\x01\x00\x40', d, re.S):
            z = match[1][0]
            j = match[2][0]-81
            speed = struct.unpack_from('<f', d, match.end())[0]
            pos = match.end()+4+(z&1)
            count = z//2
            width = (count+2)//4
            mask = int.from_bytes(d[pos:pos+width], 'little')
            pos += width
            coords = []
            for k in range(count*2):
                if k >= 2 and (mask >> (k-2)) & 1:
                    coords.append(coords[-2]+struct.unpack_from('b', d, pos)[0])
                    pos += 1
                else:
                    coords.append(struct.unpack_from('<h', d, pos)[0])
                    pos += 2
            pts = [[x*2+7358,y*2+7412] for x,y in zip(coords[::2],coords[1::2])]
            routes[j] = (ms,speed,pts)
            emit('rotas',ms,campeao=names[j],velocidade=round(speed,4),flag_extra=z&1,pontos=pts)
        continue
    detail = target = code = ''
    if op in (1131,1266):
        pending = (ms,pid,op)
        continue
    if op == 1283:
        if not pending or pending[:2] != (ms,pid):
            continue
        op = pending[2]
        pending = None
        code = data[13:].hex()
        target = names[targets.index(code)] if code in targets else ''
        action = 'ataque'
    elif op == 901:
        offset = data.rindex(b'\xaa'*4)+20
        code = data[offset:offset+4].hex()
        action = slots[pid].get(code,'outro_901')
        if code[:2] in ('cc','ca') and code[2:] in summoners:
            action = 'D' if code[:2] == 'cc' else 'F'
            detail = summoners[code[2:]]
        if pid == 1 and action in ('Q','W','E','R'):
            detail = forms.get(code,'')
    else:
        if op == 603 and not dead[pid]:
            continue
        dead[pid] = op == 197
        action = 'morte' if dead[pid] else 'renascimento'
    x,y,age = position(pid,ms)
    emit('acoes',ms,campeao=names[pid],tipo=action,detalhe=detail,alvo=target,codigo=code,
         opcode=op,x=x,y=y,idade_rota_ms=age)
if not args.ao_vivo:
    for file in files.values():
        file.close()
