"""고른 무료 3D 자료(폴리헤이븐, CC0)를 한 번 받는다. 받은 파일은 확인값(md5)을 맞춰 본다."""
import hashlib, json, pathlib, sys, time, urllib.request

UA = {"User-Agent": "eungmo-snow-village/1.0 (one-time download of about 24 CC0 assets for a 3D village)"}
OUT, LIMIT = pathlib.Path(sys.argv[1]), 480 * 1024 * 1024
total, note = 0, []


def get(url):
    for n in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r:
                return r.read()
        except Exception as x:
            print("다시", url, x); time.sleep(4 * (n + 1))
    raise SystemExit("못 받음 " + url)


def save(f, path):
    global total
    if total + f["size"] > LIMIT:
        raise SystemExit("정한 양(480MB)을 넘어 멈춤")
    b = get(f["url"])
    assert hashlib.md5(b).hexdigest() == f["md5"], "확인값이 다름 " + f["url"]
    path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(b)
    total += len(b)


def near(d, *want):
    for w in want:
        if w in d:
            return d[w]
    return d[sorted(d)[0]]


for line in pathlib.Path("picks.txt").read_text().split("\n"):
    if not line.strip():
        continue
    kind, name = line.split()
    try:
        files = json.loads(get(f"https://api.polyhaven.com/files/{name}"))
    except SystemExit as x:
        print("건너뜀", name, x); continue
    before, at = total, OUT / kind / name
    if kind == "models":
        b = near(files["blend"], "1k", "2k")["blend"]
        save(b, at / b["url"].rsplit("/", 1)[1])
        for p, f in b.get("include", {}).items():
            save(f, at / p)
    elif kind == "textures":
        for want in (("Diffuse", "diff", "Color"), ("nor_gl",), ("Rough", "rough")):
            for w in want:
                if w in files:
                    m = near(files[w], "2k", "1k"); f = m.get("jpg") or m.get("png")
                    save(f, at / f["url"].rsplit("/", 1)[1]); break
    else:
        f = near(files["hdri"], "2k", "1k")["hdr"]; save(f, at / f["url"].rsplit("/", 1)[1])
    print(f"{kind} {name} {(total - before) / 1e6:.1f}MB"); note.append(f"{kind} {name} https://polyhaven.com/a/{name}")
    time.sleep(.5)
(OUT / "출처.txt").write_text("폴리헤이븐(https://polyhaven.com) 무료 자료, 이용 조건 CC0(상업용 가능, 출처 표시 의무 없음), 2026-12-29 받음\n" + "\n".join(note) + "\n", encoding="utf-8")
print(f"모두 {total / 1e6:.1f}MB")
