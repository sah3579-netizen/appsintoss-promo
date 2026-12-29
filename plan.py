"""go.json의 장면들을 스무 대쯤에 고르게 나눈다"""
import json
g = json.load(open("go.json")); n = sum(b - a for a, b in g["shots"].values()); c = max(12, -(-n // g.get("parts", 20))); L = []
for s, (a, b) in g["shots"].items():
    k = max(1, -(-(b - a) // c) if b - a > c * 1.25 else 1); L += [{"s": s, "a": a + (b - a) * i // k, "b": a + (b - a) * (i + 1) // k} for i in range(k)]
print("parts=" + json.dumps(L)); print("w=%d\nspp=%d\ntag=%s\ncode=%s\nfps=%d" % (g["w"], g["spp"], g["tag"], g.get("code", "scenes.py"), g.get("fps", 15)))
