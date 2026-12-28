"""Расписание английского канала @ajdahahistoryen: 2 шортса в день, время — по Нью-Йорку (12:00 и 19:00, EST = UTC-5).
Эпизоды: ~/Downloads/spira_like/episodes_en/<ep>/ с *_en_v1.mp4 и post_en.txt (TITLE: …, дальше описание, последняя строка — хэштеги).
Пишет schedule_en.json; ассет в релизе «videos» — EN_<ep>.mp4."""
import datetime, json, os, re
EP = os.path.expanduser("~/Downloads/spira_like/episodes_en")
START = datetime.date(2026, 12, 10)
ORDER = ["35_ablai", "K01_mongol_knight", "37_baybars", "B07_kalka", "19_babur", "39_shirak", "31_ulugbek", "B01_talas", "32_kurmanjan", "40_kenesary", "B02_anyrakay",
         None,  # 15.12 19:00 — пусто: свои EN-ролики по плану с 16.12
         "E01_christmas_truce", "E02_legion_samurai",
         "E03_operation_mincemeat", "E04_dancing_plague",
         "E05_viking_mongol", "E06_yamaguchi",
         "E07_dyatlov_pass", "E08_aztec_conquistador",
         "E09_voynich", "E10_knight_samurai",
         "E11_simo_hayha", "E12_db_cooper",
         "E13_tunguska", "E14_gladiator_ninja",
         "E15_ching_shih",
         # перезалив с запиканным матом: оригиналы получили 18+ (мат рядом со смертью) и не попадали в ленту Shorts
         ("E01_christmas_truce", "r"),  # 23.12 19:00 NY = 24.12 сочельник
         ("E08_aztec_conquistador", "r"),
         # новая партия (выбор 22.12: «делай подряд»), без мата
         "E16_spartan_samurai", "E17_mary_celeste",
         "E18_zulu_redcoat", "E19_emu_war",
         "E20_mongol_samurai", "E21_roanoke",
         "E22_pirate_ninja", "E23_ghost_army",
         "E24_onoda", "E25_violet_jessop",
         "E26_karansebes", "E27_mad_jack",
         # январская партия (выбор 29.12: «делай подряд»)
         "E28_viking_samurai", "E29_flight19",
         "E30_immortal_spartan", "E31_lake_nyos",
         "E32_templar_mamluk", "E33_cambyses",
         "E34_hussar_janissary", "E35_halifax",
         "E36_gurkha_samurai", "E37_tambora_1816",
         "E38_petrov", "E39_wojtek"]  # по 2 в день; None = пропуск слота
SLOTS = ["12:00", "19:00"]
NY = -5
out = []
for n, ep in enumerate(ORDER):
    if ep is None: continue
    ep, suf = ep if isinstance(ep, tuple) else (ep, "")
    folder = os.path.join(EP, ep)
    vids = [f for f in os.listdir(folder) if f.endswith("_en_v1.mp4")] if os.path.isdir(folder) else []
    local = datetime.datetime.combine(START + datetime.timedelta(days=n // 2), datetime.time.fromisoformat(SLOTS[n % 2]))
    when = local + datetime.timedelta(hours=4 - NY)
    key = "EN_" + ep + ("_" + suf if suf else "")
    if not vids or not os.path.exists(os.path.join(folder, "post_en.txt")):
        print("ещё не готов:", ep)
        out.append({"key": key, "pending": True, "publish_baku": when.isoformat(), "instagram": False, "asset": key + ".mp4", "title": "", "description": "", "tags": [], "long": False})
        continue
    txt = open(os.path.join(folder, "post_en.txt")).read().strip()
    title = re.match(r"TITLE:\s*(.+)", txt).group(1).strip()
    body = txt.split("\n", 1)[1].strip()
    tags = re.findall(r"#(\w+)", body.splitlines()[-1])
    out.append({"key": key, "file": vids[0], "asset": key + ".mp4", "publish_baku": when.isoformat(), "title": title, "description": body,
                "tags": [t for t in tags if t != "shorts"], "local_time": local.strftime("%H:%M NY"), "long": False, "instagram": False,
                "size_mb": round(os.path.getsize(os.path.join(folder, vids[0])) / 1e6, 1)})
json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schedule_en.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "EN роликов, с", out[0]["publish_baku"], "по", out[-1]["publish_baku"])
