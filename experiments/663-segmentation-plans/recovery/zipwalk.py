import struct, zlib
def entries(b):
    """Walk a zip's local file headers from the start (works with junk after the archive)."""
    i = 0; out = []
    while b[i:i+4] == b'PK\x03\x04' and len(out) < 5000:
        flag, meth = struct.unpack('<HH', b[i+6:i+10])
        csize, usize = struct.unpack('<II', b[i+18:i+26])
        nlen, xlen = struct.unpack('<HH', b[i+26:i+30])
        name = b[i+30:i+30+nlen].decode('utf-8', 'replace'); j = i + 30 + nlen + xlen
        if meth == 8:
            d = zlib.decompressobj(-15)
            try: data = d.decompress(b[j:j + (csize or 4 << 20)])
            except zlib.error: break
            used = (csize or (len(b[j:j + (4 << 20)]) - len(d.unused_data)))
        else:
            data = b[j:j+csize]; used = csize
        j += used
        if flag & 8:
            j += 16 if b[j:j+4] == b'PK\x07\x08' else 12
        out.append((name, data)); i = j
    return out
