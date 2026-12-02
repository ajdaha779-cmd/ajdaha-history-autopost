#!/bin/zsh
# Одноразово: подключить канал Ajdaha History к автовыкладке (вход на сайте Google, пароль никуда не передаётся)
cd ~/REELS/ajdaha-autopost || exit 1
python3 tools/youtube_auth.py
echo; echo "Можно закрыть окно и написать Claude."
