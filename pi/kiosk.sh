#!/bin/bash
# Mở 2 cửa sổ toàn màn hình khi Pi khởi động:
#   HDMI 0 (màn hình nằm ngửa dưới kim tự tháp): chế độ hologram
#   HDMI 1 (máy chiếu): phụ đề, câu hỏi, bảng điểm
# Yêu cầu: chạy giao diện X11 (sudo raspi-config → Advanced Options → Wayland → X11)
# Tự chạy: thêm dòng  @/home/pi/histobox/pi/kiosk.sh  vào ~/.config/lxsession/LXDE-pi/autostart

HDMI0_WIDTH=1920          # chiều ngang màn hình ở cổng HDMI 0, đổi nếu khác
URL=http://localhost:8000
BROWSER=$(command -v chromium-browser || command -v chromium)

sleep 8                   # chờ dịch vụ histobox khởi động
xset s off; xset -dpms; xset s noblank

COMMON="--kiosk --noerrdialogs --disable-infobars --no-first-run --check-for-update-interval=31536000 --autoplay-policy=no-user-gesture-required"

$BROWSER $COMMON --user-data-dir=/tmp/hb-holo --window-position=0,0 "$URL/?mode=holo" &
sleep 3
$BROWSER $COMMON --user-data-dir=/tmp/hb-screen --window-position=$HDMI0_WIDTH,0 "$URL/?mode=screen&autostart=1" &
