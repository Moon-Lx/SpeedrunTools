# -*- coding: utf-8 -*-
"""戦闘タイマーmod 量産ジェネレータ(EN/JP両対応)。

対象戦闘リスト草案.csv の判定が「対象*」の全ミッションに対し、
  * type-2ヘッダへタイマーレコード (kind4, カウントアップ, 5999秒, spr=ti_h)
  * HE08_MS107のti_hペア(標準タイマースキン)を末尾に追加
  * リマスターHD画像 ({US|JP}_<名前>_bar{既存type24数}.png) を同梱
した1つのOpenKH mod(msn/us + msn/jp)を mod/ に生成する。
"""
import csv
import pathlib
import shutil
import struct
import sys
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from kh2bar import parse_bar  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "mod"
TARGET_SEC = 5999

LANGS = [
    {"tag": "us", "prefix": "US_",
     "msn": [ROOT / "extracted/kh2_fifth.hed_out/original/msn/us",
             ROOT / "extracted/kh2_first.hed_out/original/msn/us"],
     "rm": [ROOT / "extracted/kh2_fifth.hed_out/remastered/msn/us",
            ROOT / "extracted/kh2_first.hed_out/remastered/msn/us"]},
    {"tag": "jp", "prefix": "JP_",
     "msn": [ROOT / "extracted/jp/kh2_fourth.hed_out/original/msn/jp",
             ROOT / "extracted/jp/kh2_fifth.hed_out/original/msn/jp",
             ROOT / "extracted/jp/kh2_first.hed_out/original/msn/jp"],
     "rm": [ROOT / "extracted/jp/kh2_fourth.hed_out/remastered/msn/jp",
            ROOT / "extracted/jp/kh2_fifth.hed_out/remastered/msn/jp",
            ROOT / "extracted/jp/kh2_first.hed_out/remastered/msn/jp"]},
]


def build_bar(entries, mset_word):
    n = len(entries)
    head = 16 + 16 * n
    blobs, offs = [], []
    pos = head
    for e in entries:
        pos = (pos + 15) & ~15
        offs.append(pos)
        blobs.append(e.data)
        pos += len(e.data)
    out = bytearray()
    out += b"BAR\x01" + struct.pack("<IiI", n, 0, mset_word)
    for e, off in zip(entries, offs):
        out += struct.pack("<HH", e.type, e.duplicate) + e.name.encode()[:4].ljust(4, b"\x00")
        out += struct.pack("<II", off, len(e.data))
    for blob, off in zip(blobs, offs):
        out += b"\x00" * (off - len(out))
        out += blob
    return bytes(out)


def patch_header(hdr, sprite_ref):
    """タイマーレコードを追加する。既存の隠しタイマーレコードがある場合は
    パラメータをカウントアップ+表示化に書き換える(スクリプト側の未使用を確認済み)。"""
    off = 0x1C
    while True:
        if off + 4 > len(hdr):
            return None, "終端なし"
        tag = struct.unpack_from("<I", hdr, off)[0]
        if tag == 0:
            break
        nparams, kind = tag >> 16, tag & 0xFFFF
        if nparams == 1:
            off += 8
        elif nparams == 4:
            if kind == 4:
                hdr2 = bytearray(hdr)
                struct.pack_into("<4I", hdr2, off + 4, 0, TARGET_SEC, 0, sprite_ref)
                return bytes(hdr2), None
            off += 20
        else:
            return None, f"未知レコードtag={tag:#x}"
    rec = struct.pack("<5I", 0x00040004, 0, TARGET_SEC, 0, sprite_ref)
    return hdr[:off] + rec + hdr[off:], None


def gen_lang(cfg, targets, assets):
    donor_bar = None
    for base in cfg["msn"]:
        p = base / "HE08_MS107.bar"
        if p.exists():
            donor_bar = parse_bar(p.read_bytes())
            break
    ti = [e for e in donor_bar if e.name == "ti_h" and e.type in (24, 25)]
    hd_png = None
    for base in cfg["rm"]:
        p = base / "HE08_MS107.bar" / f"{cfg['prefix']}HE08_MS107_bar0.png"
        if p.exists():
            hd_png = p
            break
    assert len(ti) == 2 and hd_png, cfg["tag"]

    tag = cfg["tag"]
    (OUT / f"msn/{tag}").mkdir(parents=True, exist_ok=True)
    ok, skipped = [], []
    for name in targets:
        src = rm = None
        for base, rbase in zip(cfg["msn"], cfg["rm"]):
            if (base / f"{name}.bar").exists():
                src = base / f"{name}.bar"
                rm = rbase / f"{name}.bar"
                break
        if src is None:
            skipped.append((name, "msnなし"))
            continue
        raw = src.read_bytes()
        entries = parse_bar(raw)
        mset_word = struct.unpack_from("<I", raw, 12)[0]
        n24 = sum(1 for e in entries if e.type == 24)
        sprite_ref = len(entries) + 1
        hdr2, err = patch_header(bytearray([e for e in entries if e.type == 2][0].data), sprite_ref)
        if err:
            skipped.append((name, err))
            continue
        out_entries = []
        for e in entries:
            if e.type == 2:
                e = type(e)(e.type, e.duplicate, e.name, e.offset, len(hdr2), bytes(hdr2))
            out_entries.append(e)
        out_entries.extend(ti)
        out_bar = build_bar(out_entries, mset_word)
        parse_bar(out_bar)
        rel = f"msn/{tag}/{name}.bar"
        (OUT / rel).write_bytes(out_bar)
        assets.append(rel)

        rdir = OUT / f"remastered/msn/{tag}/{name}.bar"
        rdir.mkdir(parents=True, exist_ok=True)
        if rm and rm.exists():
            for p in sorted(rm.glob("*.png")):
                shutil.copy(p, rdir / p.name)
                assets.append(f"remastered/msn/{tag}/{name}.bar/{p.name}")
        newpng = f"{cfg['prefix']}{name}_bar{n24}.png"
        shutil.copy(hd_png, rdir / newpng)
        assets.append(f"remastered/msn/{tag}/{name}.bar/{newpng}")
        ok.append(name)
    return ok, skipped


def main():
    with open(HERE / "対象戦闘リスト草案.csv", encoding="utf-8-sig") as f:
        targets = [r["ミッション"] for r in csv.DictReader(f) if r["判定"].startswith("対象")]
    print(f"対象 {len(targets)} 件")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)

    assets = []
    for cfg in LANGS:
        ok, skipped = gen_lang(cfg, targets, assets)
        print(f"[{cfg['tag']}] 生成 {len(ok)} / スキップ {len(skipped)}")
        for s in skipped:
            print("   skip:", s)

    lines = ["title: KH2FM Battle Timer",
             "description: In-game count-up battle timer for RTA practice "
             "(forced battles with victory bonuses). EN/JP.",
             "assets:"]
    for a in assets:
        lines += [f"  - name: {a}", "    method: copy", "    source:", f"      - name: {a}"]
    (OUT / "mod.yml").write_text("\n".join(lines) + "\n", encoding="utf-8")

    z = HERE / "kh2-battle-timer.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_DEFLATED) as zf:
        zf.write(OUT / "mod.yml", "mod.yml")
        for doc in ("導入手順.md", "Installation_Guide_EN.md", "対象外戦闘一覧_Excluded_Battles.md"):
            if (HERE / doc).exists():
                zf.write(HERE / doc, doc)
        for a in assets:
            zf.write(OUT / a, a)
    print("zip:", z)


if __name__ == "__main__":
    main()
