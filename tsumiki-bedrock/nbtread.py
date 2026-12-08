"""ジャバ版の 構造物ファイル（gzip された ビッグエンディアン NBT）を 読む"""
import gzip, struct


def read(path):
    d = gzip.decompress(open(path, 'rb').read())
    p = [0]

    def rd(fmt):
        v = struct.unpack_from('>' + fmt, d, p[0])
        p[0] += struct.calcsize('>' + fmt)
        return v[0]

    def rs():
        n = rd('H'); s = d[p[0]:p[0] + n].decode('utf-8'); p[0] += n; return s

    def pl(t):
        if t == 1: return rd('b')
        if t == 2: return rd('h')
        if t == 3: return rd('i')
        if t == 4: return rd('q')
        if t == 5: return rd('f')
        if t == 6: return rd('d')
        if t == 7: n = rd('i'); v = list(d[p[0]:p[0] + n]); p[0] += n; return v
        if t == 8: return rs()
        if t == 9:
            et = rd('b'); n = rd('i'); return [pl(et) for _ in range(n)]
        if t == 10:
            o = {}
            while True:
                tt = rd('b')
                if tt == 0: return o
                k = rs(); o[k] = pl(tt)
        if t == 11: n = rd('i'); return [rd('i') for _ in range(n)]
        if t == 12: n = rd('i'); return [rd('q') for _ in range(n)]
        raise ValueError(t)
    t = rd('b'); rs()
    return pl(t)
