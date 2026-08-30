# -*- coding: utf-8 -*-
"""タイマーmod対象戦闘リスト生成。

ミッション登録簿(dbg) × JP fourth ardのMission命令 × 敵出現テーブル ×
マップ一覧 × 敵ステータス を突合し、レビュー用CSVを出力する。
"""
import csv
import pathlib
import re
import struct
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from kh2bar import parse_bar  # noqa: E402
from msg_decode import load_msg_bar  # noqa: E402

ARD = ROOT / "extracted/jp/kh2_fourth.hed_out/original/ard/jp"
MSN5 = ROOT / "extracted/kh2_fifth.hed_out/original/msn/us"
MSN1 = ROOT / "extracted/kh2_first.hed_out/original/msn/us"
DBG = ROOT / "extracted/kh2_fifth.hed_out/original/dbg"
FIN = ROOT / "output/final"

WORLD = {"al": "アグラバー", "bb": "ビーストキャッスル", "ca": "ポートロイヤル",
         "dc": "ディズニーキャッスル", "eh": "TWTNW", "es": "(システム)",
         "hb": "ホロウバスティオン", "he": "オリンポス", "lk": "プライドランド",
         "lm": "アトランティカ", "mu": "ランドオブドラゴン", "nm": "ハロウィンタウン",
         "po": "100エーカーの森", "tr": "スペースパラノイド", "tt": "トワイライトタウン",
         "wi": "タイムレスリバー", "wm": "ワールドマップ", "zz": "(デバッグ)"}
KINDNAME = {4: "timer", 5: "count", 6: "gauge", 7: "combo", 9: "watch"}
MINIGAME = re.compile(r"KINOKO|WORK_|SKATE|GIMMICK|WORLDMAP|^HE_COL|BAGGAGE|LETTER"
                      r"|PERFORM|CLEAN|POSTER|WORM|MS_[OPS]$|TT04_MS0[012]$|TT05_MS40[1-5]$")
TESTPAT = re.compile(r"^TEST_|^RESULT$|YASUI")
OVERRIDE = {
    "AL09_GIMMICK":     ("対象", "ユーザー指定: 守護像の住処の戦闘(GIMMICK名だがボーナス有)"),
    "TT05_AXEL":        ("対象", "ユーザー指定: 空き地アクセル戦(ボーナス無しだが実戦闘)"),
    "TT05_MS403":       ("対象", "ユーザー指定: 空き地ダスク戦"),
    "TT10_WORK_MIRROR": ("対象", "ユーザー指定: シャドウロクサス戦(鏡)"),
    "TT36_WORK_FIGURE": ("対象", "ユーザー指定: トンネルのヴィヴィ複製戦"),
    "TT05_MS404":       ("対象(追加提案)", "spawn=アクセル。ボーナス付きのアクセル戦実体とみられる"),
    "TT20_AXEL":        ("対象(追加提案)", "STT地下広間アクセル最終戦(ボーナス無しだが実戦闘)"),
}


def collect_mission_progs():
    out = {}
    for path in sorted(ARD.glob("*.ard")):
        mp = path.stem
        try:
            bar = parse_bar(path.read_bytes())
        except Exception:
            continue
        for e in bar:
            if e.type != 13:
                continue
            d, pos = e.data, 0
            while pos + 4 <= len(d):
                pid, ln = struct.unpack_from("<hh", d, pos)
                if (pid == -1 and ln == 0) or ln <= 4:
                    break
                body = d[pos + 4:pos + ln]
                pos += ln
                pc = 0
                while pc + 4 <= len(body):
                    op, n = struct.unpack_from("<HH", body, pc)
                    if op == 0x15:
                        name = body[pc + 8:pc + 4 + n * 4].rstrip(b"\0").decode("ascii", "replace")
                        out.setdefault(name.upper(), {}).setdefault(mp, set()).add(pid)
                    pc += 4 + n * 4
    return out


_MSGCACHE = {}


def objective(world, mid):
    if not mid:
        return ""
    if world not in _MSGCACHE:
        m = {}
        for pat, mode in ((ROOT / f"extracted/jp/kh2_fifth.hed_out/original/msg/jp/{world}.bar", "jp_best"),
                          (ROOT / f"extracted/jp/kh2_fourth.hed_out/original/msg/jp/{world}.bar", "jp_best"),
                          (ROOT / f"extracted/jp/kh2_first.hed_out/original/msg/jp/{world}.bar", "jp_best"),
                          (ROOT / f"extracted/kh2_fifth.hed_out/original/msg/us/{world}.bar", "us"),
                          (ROOT / f"extracted/kh2_first.hed_out/original/msg/us/{world}.bar", "us")):
            if pat.exists():
                try:
                    for k, v in load_msg_bar(str(pat), mode).items():
                        m.setdefault(k, v)
                except Exception:
                    pass
        _MSGCACHE[world] = m
    t = " ".join(str(_MSGCACHE[world].get(mid, "")).split())
    t = t.replace("{icon:223}", "△")
    return re.sub(r"\{icon:\d+\}", "(ボタン)", t)


def widgets_of(name):
    for base in (MSN5, MSN1):
        p = base / f"{name}.bar"
        if p.exists():
            try:
                es = parse_bar(p.read_bytes())
                h = [e for e in es if e.type == 2][0].data
            except Exception:
                return [], base is MSN1, 0, ""
            import struct as _st
            msgid = _st.unpack_from("<H", h, 0xA)[0]
            mapcode = es[0].name.lower()
            out = []
            off = 0x1C
            while off + 4 <= len(h):
                tag = struct.unpack_from("<I", h, off)[0]
                if tag == 0:
                    break
                kind, np = tag & 0xFFFF, tag >> 16
                if np in (1, 4):
                    if np == 4:
                        sp = struct.unpack_from("<H", h, off + 0x10)[0]
                        out.append((kind, sp))
                    off += 4 + np * 4
                else:
                    break
            return out, base is MSN1, msgid, mapcode
    return [], False, 0, ""


def episode(world, nm, is_stt):
    if is_stt:
        return "ロクサス編"
    EP = {
        "AL09_GIMMICK": "1回目", "AL13_TRAP": "1回目", "AL13_TRAP_FREE": "1回目",
        "AL13_TRAP_FREE2": "1回目",
        "AL14_MS_K": "2回目", "AL14_MS_L": "2回目", "AL14_MS_M": "2回目",
        "AL14_MS_O": "2回目", "AL14_MS_P": "2回目", "AL14_MS_S": "2回目",
        "CA09_MEDAL": "2回目", "CA10_MEDAL": "2回目", "CA12_MEDAL": "2回目",
        "CA13_MEDAL": "1回目", "CA14_MEDAL": "2回目", "CA15_MEDAL": "2回目",
        "SHIP_BATTLE": "2回目",
        "HB09_MS901": "2回目", "HB13_MS902": "2回目",
        "TT03_MS400": "2回目", "TT04_MS500": "2回目", "TT04_MS901": "1回目",
        "TT04_MS00": "ロクサス編", "TT04_MS01": "ロクサス編", "TT04_MS02": "ロクサス編",
        "TT05_AXEL": "ロクサス編", "TT05_MS401": "ロクサス編", "TT05_MS402": "ロクサス編",
        "TT05_MS403": "ロクサス編", "TT05_MS404": "ロクサス編", "TT05_MS405": "ロクサス編",
        "TT20_AXEL": "ロクサス編", "TT10_WORK_MIRROR": "ロクサス編",
        "TT14_MS001": "3回目", "TT40_MS002": "3回目", "TT40_MS003": "3回目",
        "TT10_WORK_TIMBER": "―", "TT12_WORK_BOX": "―",
        "BB08_GIMMICK": "―", "BB12_GIMMICK": "―", "A_SCT_GIMMICK": "―",
    }
    if nm in EP:
        return EP[nm]
    if "KINOKO" in nm:
        return "クリア後/FM追加"
    if "FM_" in nm or "CONFINE" in nm:
        return "クリア後/FM追加"
    if world in ("wm", "zz", "es") or nm.startswith(("TEST_", "HE_COL", "ZZ36_"))             or nm in ("WORLDMAP", "RESULT") or "YASUI" in nm:
        return "―"
    if re.search(r"SKATE|WORK_|BAGGAGE|LETTER|PERFORM|CLEAN|POSTER|WORM", nm):
        return "ロクサス編" if nm.startswith(("TT06", "TT07")) else "―"
    if world == "lm" or world == "po":
        m = re.search(r"MS(\d)\d\d", nm)
        return f"エピソード{m.group(1)}" if m else "―"
    m = re.search(r"MS(\d)\d\d", nm)
    if not m:
        return "―"
    d = m.group(1)
    if world == "tt":
        return {"6": "2回目", "7": "1回目", "3": "2回目", "8": "3回目",
                "0": "3回目", "1": "ロクサス編", "2": "ロクサス編"}.get(d, "―")
    if world == "hb":
        return {"1": "1回目", "4": "2回目", "5": "1000体戦",
                "6": "クリア後(セフィロス)", "9": "2回目"}.get(d, "―")
    return {"1": "1回目", "2": "2回目", "3": "3回目", "5": "特殊"}.get(d, "―")


def main():
    mission_progs = collect_mission_progs()
    print("missions in ard:", len(mission_progs))

    maps = {}
    with open(FIN / "マップ一覧.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            maps[r["マップID"]] = r["部屋名"]
    jpname = {}
    with open(FIN / "敵ステータス.csv", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            if r["Name"] and r["日本語名"]:
                jpname[r["Name"]] = r["日本語名"]
    with open(FIN / "敵出現テーブル.csv", encoding="utf-8-sig") as f:
        spawn = list(csv.DictReader(f))

    def nm_of(r):
        if r["敵(日本語名)"]:
            return r["敵(日本語名)"]
        ent = r["敵(Entity)"]
        base = re.sub(r"^\([A-Z0-9]+\) ", "", ent)
        for cand in (base, re.sub(r" \(.*\)$", "", base)):
            if cand in jpname:
                return jpname[cand]
        return base

    def battles_for(mapid, progs):
        toks = {f"btl:0x{p:x}" for p in progs}
        boss, mobs = [], {}
        for r in spawn:
            if r["マップID"] != mapid:
                continue
            used = r["使用プログラム"] or ""
            if not any(re.search(rf"{re.escape(t)}(\(|\s|$)", used) for t in toks):
                continue
            if r["種別"] == "ボス":
                if "(B99)" in r["敵(Entity)"] or "Limit Cut" in r["敵(Entity)"]:
                    continue
                b = nm_of(r)
                if b not in boss:
                    boss.append(b)
            else:
                k = nm_of(r)
                mobs[k] = mobs.get(k, 0) + int(r["体数"] or 0)
        return boss, mobs

    def map_bosses(mapid):
        out = []
        for r in spawn:
            if r["マップID"] == mapid and r["種別"] == "ボス":
                b = nm_of(r)
                if b not in out:
                    out.append(b)
        return out

    rows = []
    for f in sorted(DBG.glob("mission-*.dbg")):
        world = f.stem.split("-")[1]
        d = f.read_bytes()
        n = struct.unpack_from("<I", d, 0)[0]
        for i in range(n):
            rec = d[4 + i * 36: 4 + (i + 1) * 36]
            nm = rec[:26].rstrip(b"\x00").decode()
            b1, b2, b3 = struct.unpack("<HHH", rec[30:36])
            wid, is_stt, msgid, mapcode = widgets_of(nm)
            wcode = (mapcode[:2] if mapcode else nm[:2].lower())
            goal = objective(wcode, msgid)
            wtxt = "+".join(f"{KINDNAME.get(k, k)}{'(隠)' if sp == 0 else ''}" for k, sp in wid)
            judge, reason = "対象", ""
            if world in ("wm", "zz", "es") or TESTPAT.search(nm):
                judge, reason = "除外", "デバッグ/システム"
            elif MINIGAME.search(nm):
                judge, reason = "除外", "ミニゲーム/キノコ/コロシアム"
            elif world == "lm":
                judge, reason = "除外提案", "アトランティカ(リズムゲーム)"
            elif b1 == b2 == b3 == 0:
                judge, reason = "除外", "勝利ボーナス無し"
            elif any(k == 4 and sp > 0 for k, sp in wid):
                judge, reason = "除外(表示のみ)", "純正タイマー有(計測記録は可)"
            elif nm == "SHIP_BATTLE":
                judge, reason = "要判断", "海戦(PR)"
            elif any(k in (5, 6) and sp > 0 for k, sp in wid):
                judge, reason = "対象(共存確認)", "純正ゲージ/カウンタと共存テスト要"
            else:
                reason = "勝利ボーナス有・表示衝突なし"
            if judge.startswith("対象") and any(k in goal for k in ("を押すと", "を入力すると", "セーブする", "近づいてみ", "現れます")):
                judge, reason = "除外提案", "チュートリアル文言(戦闘でない可能性)"
            if nm in OVERRIDE:
                judge, reason = OVERRIDE[nm]

            mp_progs = mission_progs.get(nm.upper(), {})
            mapids = sorted(mp_progs)
            if not mapids and re.match(r"^[A-Z]{2}\d\d", nm):
                mapids = [nm[:4].lower()]
            mapnames, bosses, mobs_s = [], [], []
            for mid in mapids:
                mapnames.append(maps.get(mid, mid))
                if mid in mp_progs:
                    b, mo = battles_for(mid, mp_progs[mid])
                else:
                    b, mo = map_bosses(mid), {}
                    b = [x + "(prog未特定)" for x in b]
                bosses += [x for x in b if x not in bosses]
                if not b and not mo:
                    allmo = {}
                    for r2 in spawn:
                        if r2["マップID"] == mid and r2["種別"] != "ボス":
                            k2 = nm_of(r2)
                            allmo[k2] = allmo.get(k2, 0) + int(r2["体数"] or 0)
                    mo = allmo
                    if mo:
                        mobs_s.append("(マップ全体)")
                top = sorted(mo.items(), key=lambda kv: -kv[1])[:3]
                mobs_s += [f"{k}x{v}" for k, v in top]
            if reason == "デバッグ/システム":
                continue
            if judge == "除外" and reason == "勝利ボーナス無し" and bosses:
                judge, reason = "要判断", "ボーナス無しだがボス出現: " + "、".join(bosses[:2])
            rows.append({"ワールド": WORLD.get(world, world),
                         "エピソード": episode(world, nm, is_stt),
                         "マップ名": " / ".join(mapnames), "ミッション": nm,
                         "ミッション目標(ゲーム内文)": goal,
                         "出現ボス": "、".join(bosses), "主な雑魚": "、".join(mobs_s[:4]),
                         "内部ID": f"{b1}/{b2}/{b3}", "ウィジェット": wtxt,
                         "判定": judge, "理由": reason})

    out = pathlib.Path(__file__).resolve().parent / "対象戦闘リスト.csv"
    with out.open("w", newline="", encoding="utf-8-sig") as fp:
        w = csv.DictWriter(fp, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("written", len(rows), "rows ->", out)
    for r in rows:
        if r["ミッション"] in ("BB05_MS104A", "HB01_MS601", "DC07_FM_NAZO",
                               "EH14_MS103", "TT02_MS201", "WI01_MS101"):
            print(r["ミッション"], "|", r["エピソード"], "|", r["マップ名"],
                  "|", r["出現ボス"], "|", r["主な雑魚"][:44])


if __name__ == "__main__":
    main()
