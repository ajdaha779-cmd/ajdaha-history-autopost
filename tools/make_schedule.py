"""Расписание выкладки Ajdaha History: 2 ролика в день (12:00 и 20:00 по Баку) в логическом порядке серий.
Читает post.txt каждого эпизода и пишет schedule.json (название, описание, теги, файл, время)."""
import datetime, json, os, re
EP = os.path.expanduser("~/Downloads/spira_like/episodes")
START = datetime.date(2026, 12, 3)
DAYS = [["36_jalaladdin", "37_baybars"], ["38_timurmalik", "K01_mongol_knight"], ["39_shirak", "40_kenesary"],
        ["L02_steppe_heroes", "35_ablai"], ["B02_anyrakay", "32_kurmanjan"], ["B01_talas", "31_ulugbek"],
        ["19_babur", "27_nadir"], ["B04_dandanaqan", "B05_geoktepe"], ["41_david", "42_ismail"],
        ["43_vardan", "20_shamil"], ["44_hadjimurat", "B06_sarikamish"], ["34_babek", "26_saladin"],
        ["08_tomyris", "29_gaugamela"], ["23_caesar_pirates", "25_spartacus"], ["28_joan", "B03_vorskla"],
        ["21_janissary", "22_charles12"], ["24_ermak", "33_napoleon_egypt"], ["30_rasputin"]]
SLOTS = ["12:00", "20:00"]
SKIP = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "already_posted.json"))))
order = [ep for day in DAYS for ep in day if ep not in SKIP]
missing = [ep for ep in order if not [f for f in os.listdir(os.path.join(EP, ep)) if f.endswith("_v1.mp4")]]
if missing: print("нет файлов (пропускаю):", missing)
order = [ep for ep in order if ep not in missing]
out = []
for n, ep in enumerate(order):
        d, s = divmod(n, 2)
        folder = os.path.join(EP, ep)
        vids = [f for f in os.listdir(folder) if f.endswith("_v1.mp4")]
        txt = open(os.path.join(folder, "post.txt")).read().strip()
        title = re.match(r"НАЗВАНИЕ:\s*(.+)", txt).group(1).strip()
        body = txt.split("\n", 1)[1].strip()
        tags = re.findall(r"#(\w+)", body.splitlines()[-1])
        long = ep.startswith("L0")
        when = datetime.datetime.combine(START + datetime.timedelta(days=d), datetime.time.fromisoformat(SLOTS[s]))
        out.append({"key": ep, "file": vids[0], "asset": f"{ep}.mp4", "publish_baku": when.isoformat(), "title": title, "description": body,
                    "tags": [t for t in tags if t != "shorts"], "long": long, "instagram": not long,
                    "size_mb": round(os.path.getsize(os.path.join(folder, vids[0])) / 1e6, 1)})
json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schedule.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "роликов,", round(sum(o["size_mb"] for o in out)), "МБ, с", out[0]["publish_baku"], "по", out[-1]["publish_baku"])
