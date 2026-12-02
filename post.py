"""Ajdaha History — автовыкладка по schedule.json (GitHub Actions, каждый час).

YouTube: за ≤ 8 ч до слота загружаем ролик с отложенной публикацией (publishAt) — выйдет ровно в 12:00/20:00 по Баку,
         даже если запуск GitHub опоздал. Опоздавший ролик (слот уже прошёл) загружается сразу публичным.
Instagram: когда время слота наступило — публикуем Reels (один за запуск). Длинные видео (L0x) — только YouTube.
Видео лежат в релизе GitHub «videos» (имя ассета = ключ эпизода). Состояние — data/posted.json (коммитится обратно).

  python post.py            — сделать всё, что пора
  python post.py status     — что вышло, что в очереди
  python post.py test-ig KEY — опубликовать один ролик в Instagram прямо сейчас (проверка)
"""
import datetime, json, os, subprocess, sys, time, urllib.error
import youtube, instagram

BASE = os.path.dirname(os.path.abspath(__file__))
SCHED = os.path.join(BASE, "schedule.json")
POSTED = os.path.join(BASE, "data", "posted.json")
VIDS = os.path.join(BASE, "videos")
BAKU = datetime.timezone(datetime.timedelta(hours=4))
YT_AHEAD = datetime.timedelta(hours=8)
LATE = datetime.timedelta(hours=48)


def load(p, d):
    return json.load(open(p)) if os.path.exists(p) else d


def save(p, o):
    json.dump(o, open(p, "w"), ensure_ascii=False, indent=1)


def log(msg):
    print(f"{datetime.datetime.now(BAKU):%d.%m %H:%M} {msg}", flush=True)


def video(item):
    os.makedirs(VIDS, exist_ok=True)
    path = os.path.join(VIDS, item["asset"])
    if not os.path.exists(path):
        subprocess.run(["gh", "release", "download", "videos", "-p", item["asset"], "-D", VIDS, "--clobber"], check=True)
    return path


def asset_url(item):
    return f"https://github.com/ajdaha779-cmd/ajdaha-history-autopost/releases/download/videos/{item['asset']}"


def yt_description(item, posted):
    d = item["description"]
    if item["key"].startswith(("36_", "37_", "38_", "39_", "40_")) and posted.get("L02_steppe_heroes", {}).get("yt"):
        d += f"\n\n🎬 Вся серия одним фильмом: https://youtu.be/{posted['L02_steppe_heroes']['yt']}"
    return d


def ig_caption(item):
    return (item["title"].replace("#shorts", "").strip() + "\n\n" + item["description"]).replace("#shorts", "#reels")[:2150]


def run():
    sched, posted = load(SCHED, []), load(POSTED, {})
    now = datetime.datetime.now(BAKU)
    ig_done_this_run = False
    for it in sched:
        when = datetime.datetime.fromisoformat(it["publish_baku"]).replace(tzinfo=BAKU)
        st = posted.setdefault(it["key"], {})
        # YouTube
        if os.environ.get("YT_REFRESH_TOKEN") and "yt" not in st and "yt_err" not in st and when - now <= YT_AHEAD:
            try:
                at = when.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ") if when > now + datetime.timedelta(minutes=15) else None
                vid = youtube.upload(video(it), it["title"], yt_description(it, posted), it["tags"], publish_at=at)
                st["yt"], st["yt_at"] = vid, (at or "сразу")
                log(f"YouTube ✓ {it['key']} → {vid} ({st['yt_at']})")
            except Exception as e:
                st["yt_try"] = st.get("yt_try", 0) + 1
                log(f"YouTube ✗ {it['key']}: {e}")
                if st["yt_try"] >= 3:
                    st["yt_err"] = str(e)[:300]
            save(POSTED, posted)
        # Instagram
        if os.environ.get("IG_TOKEN") and os.environ.get("IG_USER_ID") and it["instagram"] and "ig" not in st and "ig_err" not in st and when <= now and not ig_done_this_run:
            if now - when > LATE:
                st["ig_err"] = "опоздал больше чем на 48 ч"
            else:
                ig_done_this_run = True
                try:
                    mid = instagram.publish_reel(asset_url(it), ig_caption(it))
                    st["ig"] = mid
                    log(f"Instagram ✓ {it['key']} → {mid}")
                except Exception as e:
                    st["ig_try"] = st.get("ig_try", 0) + 1
                    log(f"Instagram ✗ {it['key']}: {e}")
                    if st["ig_try"] >= 3:
                        st["ig_err"] = str(e)[:300]
            save(POSTED, posted)
    # когда вышло длинное L02 — дописать ссылку на него в описания шортсов серии
    l02 = posted.get("L02_steppe_heroes", {}).get("yt")
    if l02 and not posted.get("_l02_links"):
        for it in sched:
            if it["key"].startswith(("36_", "37_", "38_", "39_", "40_")) and posted.get(it["key"], {}).get("yt"):
                try:
                    youtube.update_description(posted[it["key"]]["yt"], it["title"], yt_description(it, posted), it["tags"])
                except Exception as e:
                    log(f"ссылка на L02 не добавлена в {it['key']}: {e}")
        posted["_l02_links"] = True
        save(POSTED, posted)


def status():
    posted = load(POSTED, {})
    for it in load(SCHED, []):
        st = posted.get(it["key"], {})
        yt = "YT✓" if "yt" in st else ("YT✗" if "yt_err" in st else "YT…")
        ig = "—" if not it["instagram"] else ("IG✓" if "ig" in st else ("IG✗" if "ig_err" in st else "IG…"))
        print(f"{it['publish_baku'][5:16].replace('T', ' ')}  {yt} {ig:4}  {it['key']}")


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "run"
    if cmd == "status":
        status()
    elif cmd == "test-ig":
        it = [i for i in load(SCHED, []) if i["key"] == sys.argv[2]][0]
        print(instagram.publish_reel(asset_url(it), ig_caption(it)))
    else:
        run()
