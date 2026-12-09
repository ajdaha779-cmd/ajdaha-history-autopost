#!/bin/zsh
# Одноразово: подключить АНГЛИЙСКИЙ канал к автовыкладке (вход на сайте Google, пароль никуда не передаётся)
cd ~/REELS/ajdaha-autopost || exit 1
python3 tools/youtube_auth_en.py
echo; echo "Можно закрыть окно и написать Claude."
