#!/usr/bin/env python3
"""i18n/*.txt 번역 → app/src/main/res/values-*/i18n_strings.xml

- 원문은 자바 코드의 L.t("한국어", "English") 호출. 키 = "t_" + CRC32(영어 문장).
- 언어 파일은 영어 순서(source.json)와 같은 줄 순서. ⏎ = 줄바꿈, ∅ = 빈 문자열.
- 원문과 번역의 ①②③·@BotFather·{{변수}}·줄바꿈 수가 다르면 실패한다.
사용:  python3 i18n/build_strings.py      (android/ 에서)
"""
import json, re, sys, zlib, glob
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "app/src/main/java/io/github/kakaka79da/joybridge"
RES = ROOT / "app/src/main/res"
DIRS = {"en": "values", "ko": "values-ko", "ja": "values-ja", "zh-CN": "values-zh-rCN",
        "zh-TW": "values-zh-rTW", "es": "values-es", "fr": "values-fr", "de": "values-de",
        "pt-BR": "values-pt-rBR", "ru": "values-ru", "ar": "values-ar", "he": "values-iw",
        "vi": "values-vi", "id": "values-in"}
CHECK = ["①", "②", "③", "@BotFather", "{{app_name}}", "{{package}}", "JOYBRIDGE1", "123456789", "★", "⋮", "/newbot"]

pat = re.compile(r'L\.t\(\s*("(?:[^"\\]|\\.)*")\s*,\s*("(?:[^"\\]|\\.)*")\s*\)', re.S)
src = {}
for f in sorted(SRC.glob("*.java")):
    for m in pat.finditer(f.read_text()):
        ko, en = json.loads(m.group(1)), json.loads(m.group(2))
        if not en:
            continue
        k = "t_%08x" % (zlib.crc32(en.encode()) & 0xFFFFFFFF)
        if k in src and src[k]["en"] != en:
            sys.exit(f"키 충돌: {k}")
        src[k] = {"en": en, "ko": ko}
keys = list(src)

def esc(s: str) -> str:
    s = s.replace("\\", "\\\\").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    s = s.replace("'", "\\'").replace('"', '\\"').replace("\n", "\\n")
    if s[:1] in "@?":
        s = "\\" + s
    if s != s.strip(" "):          # 앞뒤 공백 보존
        s = '"' + s.replace('\\"', '\\"') + '"'
    return s

def keep_space(en: str, tr: str) -> str:
    lead = en[: len(en) - len(en.lstrip(" "))]
    trail = en[len(en.rstrip(" ")):]
    return lead + tr.strip(" ") + trail

def write(lang: str, table: dict):
    d = RES / DIRS[lang]
    d.mkdir(exist_ok=True)
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           f'<!-- 자동 생성: i18n/build_strings.py ({lang}) — 직접 고치지 말고 i18n/{lang}.txt 를 고치세요 -->',
           '<resources>']
    out += [f'    <string name="{k}">{esc(table[k])}</string>' for k in keys]
    out.append("</resources>\n")
    (d / "i18n_strings.xml").write_text("\n".join(out), encoding="utf-8")

errors = []
write("en", {k: v["en"] for k, v in src.items()})
write("ko", {k: v["ko"] for k, v in src.items()})
for path in sorted((ROOT / "i18n").glob("*.txt")):
    lang = path.stem
    lines = path.read_text(encoding="utf-8").rstrip("\n").split("\n")
    if len(lines) != len(keys):
        errors.append(f"{lang}: 줄 수 {len(lines)} ≠ {len(keys)}"); continue
    table = {}
    for i, (k, line) in enumerate(zip(keys, lines), 1):
        en = src[k]["en"]
        tr = "" if line.strip() == "∅" else line.replace("⏎", "\n")
        if en.count("\n") != tr.count("\n"):
            errors.append(f"{lang}:{i} 줄바꿈 수 다름 — {en[:30]!r}")
        for tok in CHECK:
            if (tok in en) != (tok in tr):
                errors.append(f"{lang}:{i} '{tok}' 불일치 — {en[:30]!r}")
        table[k] = keep_space(en, tr)
    write(lang, table)
    print(f"  ✔ {lang:6} {DIRS[lang]}")

if errors:
    print("\n".join(errors)); sys.exit(1)
print(f"문장 {len(keys)}개 × 언어 {len(DIRS)}개 생성 완료")
