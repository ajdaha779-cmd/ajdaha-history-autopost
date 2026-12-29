"""Расписание выкладки Ajdaha History: 2 ролика в день (12:00 и 20:00 по Баку) в логическом порядке серий.
Читает post.txt каждого эпизода и пишет schedule.json (название, описание, теги, файл, время)."""
import datetime, json, os, re
EP = os.path.expanduser("~/Downloads/spira_like/episodes")
START = datetime.date(2026, 12, 3)
DAYS = [[None, "37_baybars", "38_timurmalik"], ["K01_mongol_knight", "39_shirak", "40_kenesary", "B07_kalka"],
        ["35_ablai", "B02_anyrakay", "L02_steppe_heroes"], ["32_kurmanjan", "W1_khutulun", "B01_talas"],
        ["31_ulugbek", "W2_mandukhai", "19_babur"], ["27_nadir", "W3_tamar", "B04_dandanaqan", "L05_dzungar_wars"],
        ["B05_geoktepe", "W4_turkan", "41_david"], ["42_ismail", "W5_suyumbike", "43_vardan"],
        ["20_shamil", "44_hadjimurat", "B06_sarikamish"], ["34_babek", "26_saladin", "29_gaugamela"],
        ["23_caesar_pirates", "25_spartacus", "28_joan"], ["B03_vorskla", "21_janissary", "22_charles12"],
        ["24_ermak", "33_napoleon_egypt", "30_rasputin", "L06_timur_vs_chinggis"],
        ["X1_treasure", "X3_yam", "L03_caucasus"], ["X2_uzbek", "X4_paiza", "L04_women"], ["X5_silkroad", "X6_aral"], ["K02_batyr_samurai", "O1_composite_bow", "N1_yurt"], ["K03_mamluk_templar", "O2_lasso", "N2_rations"], ["K04_tumen_legion", "O3_sabre", "N3_kumys"], ["K05_janissary_strelets", "O4_whistling_arrow", "N4_pastures", "L07_kyrgyz"], ["B08_orbulak", "45_tauke", "B09_kondurcha"], ["B10_blue_waters", "46_isatai"], ["47_chokan", "K06_batyr_cossack"], ["48_zhalantos", "49_kashgari"], ["50_kultegin", "51_farabi"], ["B11_bulanty"], ["L08_subedei"], ["B12_mohi"], ["B13_kalka_recon"], ["B14_ain_jalut"], ["B15_anyrakay_recon"], ["52_golden_man", "B16_manzikert"], ["53_tonyukuk", "B17_qatwan"], ["54_yasa", "B18_legnica"], ["55_berkutchi", "B19_terek"], ["56_orda_words", "B20_chaldiran"]]
SLOTS = ["12:30", "16:30", "20:00"]  # по МЕСТНОМУ времени страны героя: обед и вечерний прайм-тайм
# страна, на которую рассчитан ролик → смещение от UTC (Казахстан с 2024 — единый UTC+5)
TZ = {"KZ": 5, "KG": 6, "UZ": 5, "TJ": 5, "TM": 5, "AZ": 4, "GE": 4, "AM": 4, "RU": 3, "TR": 3}
COUNTRY = {"36_jalaladdin": "UZ", "37_baybars": "KZ", "38_timurmalik": "TJ", "K01_mongol_knight": "RU", "39_shirak": "KZ", "40_kenesary": "KZ",
           "L02_steppe_heroes": "KZ", "35_ablai": "KZ", "B02_anyrakay": "KZ", "32_kurmanjan": "KG", "B01_talas": "KG", "31_ulugbek": "UZ",
           "19_babur": "UZ", "27_nadir": "AZ", "B04_dandanaqan": "TM", "B05_geoktepe": "TM", "41_david": "GE", "42_ismail": "AZ",
           "43_vardan": "AM", "20_shamil": "RU", "44_hadjimurat": "RU", "B06_sarikamish": "TR", "34_babek": "AZ", "26_saladin": "RU",
           "08_tomyris": "KZ", "29_gaugamela": "RU", "23_caesar_pirates": "RU", "25_spartacus": "RU", "28_joan": "RU", "B03_vorskla": "RU",
           "21_janissary": "TR", "22_charles12": "RU", "24_ermak": "RU", "33_napoleon_egypt": "RU", "30_rasputin": "RU", "W1_khutulun": "KZ", "W2_mandukhai": "KZ", "W3_tamar": "GE", "W4_turkan": "UZ", "W5_suyumbike": "RU", "X1_treasure": "KZ", "X2_uzbek": "UZ", "X3_yam": "RU", "X4_paiza": "KZ", "X5_silkroad": "UZ", "X6_aral": "KZ", "L03_caucasus": "AZ", "L04_women": "RU", "B07_kalka": "RU", "L05_dzungar_wars": "KZ", "L06_timur_vs_chinggis": "UZ", "L07_kyrgyz": "KG", "K02_batyr_samurai": "KZ", "O1_composite_bow": "KZ", "N1_yurt": "KZ", "K03_mamluk_templar": "KZ", "O2_lasso": "KG", "N2_rations": "KZ", "K04_tumen_legion": "RU", "O3_sabre": "UZ", "N3_kumys": "KG", "K05_janissary_strelets": "RU", "O4_whistling_arrow": "KZ", "N4_pastures": "KZ", "B08_orbulak": "KZ", "45_tauke": "KZ", "B09_kondurcha": "UZ", "B10_blue_waters": "RU", "46_isatai": "KZ", "47_chokan": "KZ", "K06_batyr_cossack": "KZ", "L08_subedei": "KZ", "48_zhalantos": "UZ", "49_kashgari": "KG", "50_kultegin": "KZ", "51_farabi": "KZ", "B11_bulanty": "KZ", "B12_mohi": "KZ", "B15_anyrakay_recon": "KZ", "B14_ain_jalut": "KZ", "B13_kalka_recon": "RU", "B16_manzikert": "RU", "52_golden_man": "KZ", "B17_qatwan": "UZ", "53_tonyukuk": "KZ", "B18_legnica": "RU", "54_yasa": "KZ", "B19_terek": "RU", "55_berkutchi": "KZ", "B20_chaldiran": "AZ", "56_orda_words": "RU"}
OVERRIDE = {"B07_kalka": "10:30", "L05_dzungar_wars": "21:00", "L06_timur_vs_chinggis": "21:00", "L07_kyrgyz": "22:00", "L08_subedei": "21:00", "B12_mohi": "20:00", "B15_anyrakay_recon": "20:00", "B14_ain_jalut": "20:00", "B13_kalka_recon": "20:00", "B16_manzikert": "20:00", "B17_qatwan": "20:00", "B18_legnica": "20:00", "B19_terek": "20:00", "B20_chaldiran": "20:00"}  # своё местное время для внеочередного ролика
SKIP = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "already_posted.json"))))
out = []
for d, day in enumerate(DAYS):
    for s, ep in enumerate(day):
        if ep is None or ep in SKIP: continue
        folder = os.path.join(EP, ep)
        vids = [f for f in os.listdir(folder) if f.endswith("_v1.mp4")] if os.path.isdir(folder) else []
        if not vids or not os.path.exists(os.path.join(folder, "post.txt")):
            print("ещё не готов (место в расписании держу):", ep)
            when = datetime.datetime.combine(START + datetime.timedelta(days=d), datetime.time.fromisoformat(OVERRIDE.get(ep, SLOTS[min(s, 2)]))) + datetime.timedelta(hours=4 - TZ[COUNTRY[ep]])
            out.append({"key": ep, "pending": True, "publish_baku": when.isoformat(), "country": COUNTRY[ep], "instagram": True, "asset": f"{ep}.mp4", "title": "", "description": "", "tags": [], "long": False})
            continue
        txt = open(os.path.join(folder, "post.txt")).read().strip()
        title = re.match(r"НАЗВАНИЕ:\s*(.+)", txt).group(1).strip()
        body = txt.split("\n", 1)[1].strip()
        tags = re.findall(r"#(\w+)", body.splitlines()[-1])
        long = ep.startswith("L0")
        cc = COUNTRY[ep]
        local = datetime.datetime.combine(START + datetime.timedelta(days=d), datetime.time.fromisoformat(OVERRIDE.get(ep, SLOTS[min(s, 2)])))
        when = local + datetime.timedelta(hours=4 - TZ[cc])  # в бакинское время (UTC+4)
        out.append({"key": ep, "file": vids[0], "asset": f"{ep}.mp4", "publish_baku": when.isoformat(), "title": title, "description": body,
                    "tags": [t for t in tags if t != "shorts"], "country": cc, "local_time": local.strftime("%H:%M"), "long": long, "instagram": not long,
                    "size_mb": round(os.path.getsize(os.path.join(folder, vids[0])) / 1e6, 1)})
json.dump(out, open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "schedule.json"), "w"), ensure_ascii=False, indent=1)
print(len(out), "роликов, с", out[0]["publish_baku"], "по", out[-1]["publish_baku"])
