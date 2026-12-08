"""コメント（// と /* */）や末尾カンマを含む JSON を読む小さな関数。"""
import json, re


def strip(s):
    out, i, n, ins = [], 0, len(s), False
    while i < n:
        c = s[i]
        if ins:
            out.append(c)
            if c == '\\':
                out.append(s[i + 1]); i += 2; continue
            if c == '"':
                ins = False
        elif c == '"':
            ins = True; out.append(c)
        elif s.startswith('//', i):
            while i < n and s[i] != '\n':
                i += 1
            continue
        elif s.startswith('/*', i):
            i = s.index('*/', i) + 2; continue
        else:
            out.append(c)
        i += 1
    t = ''.join(out)
    return re.sub(r',(\s*[}\]])', r'\1', t)


def load(path):
    with open(path, encoding='utf-8-sig') as f:
        return json.loads(strip(f.read()))
