"""Публикация Reels в Instagram @ajdaha.history (Graph API, токен системного пользователя Meta в секрете IG_TOKEN)."""
import json, os, ssl, time, urllib.error, urllib.parse, urllib.request
import certifi

API = "https://graph.facebook.com/v23.0"
RUPLOAD = "https://rupload.facebook.com/ig-api-upload/v23.0"
SSL = ssl.create_default_context(cafile=certifi.where())


def http(method, url, params=None, headers=None, body=None, timeout=120):
    data = body
    if params:
        q = urllib.parse.urlencode(params)
        if method == "GET":
            url, data = f"{url}?{q}", None
        else:
            data = q.encode()
    req = urllib.request.Request(url, data=data, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=timeout, context=SSL) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read().decode(errors='replace')[:400]}") from None


def publish_reel(path, caption):
    tok, uid = os.environ["IG_TOKEN"].strip(), os.environ["IG_USER_ID"].strip()
    size = os.path.getsize(path)
    cid = http("POST", f"{API}/{uid}/media", {"media_type": "REELS", "caption": caption, "share_to_feed": "true",
                                               "upload_type": "resumable", "access_token": tok})["id"]
    with open(path, "rb") as f:
        http("POST", f"{RUPLOAD}/{cid}", body=f.read(), timeout=900, headers={"Authorization": f"OAuth {tok}", "offset": "0", "file_size": str(size)})
    for _ in range(90):
        st = http("GET", f"{API}/{cid}", {"fields": "status_code,status", "access_token": tok})
        if st.get("status_code") == "FINISHED":
            break
        if st.get("status_code") in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Instagram не принял видео: {st}")
        time.sleep(10)
    else:
        raise RuntimeError("Instagram слишком долго обрабатывает видео")
    return http("POST", f"{API}/{uid}/media_publish", {"creation_id": cid, "access_token": tok})["id"]


def account(tok, uid):
    return http("GET", f"{API}/{uid}", {"fields": "username,account_type", "access_token": tok})
