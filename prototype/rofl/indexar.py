"""Refaz blocos.bin e indice.u32 a partir do ROFL da Elise."""
import struct
import os
from pathlib import Path
import pyarrow as pa

root = Path(os.environ.get('ROFL_DIR', Path(__file__).parent/'dados'))
b = Path(os.environ.get('ROFL_ARQUIVO', root/'partida.rofl')).read_bytes()
assert b[15:29] == b'16.24.846.9498'
limit = len(b)-int.from_bytes(b[-4:],'little')-260
i = 29
with (root/'blocos.bin').open('wb') as chunks, (root/'indice.u32').open('wb') as index:
    while i < limit:
        number, _, kind, size, compressed, _ = struct.unpack_from('<IIBIIB', b, i)
        i += 18
        raw = b[i:i+(compressed or size)]
        i += len(raw)
        data = pa.decompress(raw,size,'zstd',asbytes=True) if compressed else raw
        base = chunks.tell()
        chunks.write(data)
        pos = op = net = 0
        t = 0.
        while pos < size:
            flags = data[pos]
            pos += 1
            if flags & 128:
                t += data[pos]/1000
                pos += 1
            else:
                t = struct.unpack_from('<f',data,pos)[0]
                pos += 4
            server = struct.unpack_from('<f',data,pos)[0]
            pos += 4
            width = 1 if flags & 16 else 4
            length = int.from_bytes(data[pos:pos+width],'little')
            pos += width
            if not flags & 64:
                op = struct.unpack_from('<H',data,pos)[0]
                pos += 2
            if flags & 32:
                net = (net + struct.unpack_from('<b',data,pos)[0]) % 2**32
                pos += 1
            else:
                net = struct.unpack_from('<I',data,pos)[0]
                pos += 4
            index.write(struct.pack('<9I',kind,number,round(t*1000),round(server*1000),flags,op,net,base+pos,length))
            pos += length
        assert pos == size
assert i == limit
print('Pacotes', (root/'indice.u32').stat().st_size//36)
