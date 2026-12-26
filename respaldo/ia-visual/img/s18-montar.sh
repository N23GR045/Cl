#!/bin/bash
# IA Visual · Sesión 18 — monta los cinco clips del juego de labios.
# Uso: bash s18-montar.sh DIR   (DIR con fr-bien/, fr-muneco/, fr-rapido/ y las voces)
set -e
D=$1; cd "$D"
enc() { ffmpeg -loglevel error -y -framerate 24 -i "$1/%04d.png" -i "$2" $3 \
  -map 0:v -map 1:a -c:v libx264 -preset veryfast -crf 26 -pix_fmt yuv420p \
  -c:a aac -b:a 96k -shortest -movflags +faststart "$4"; }
enc fr-bien   s18-voz-bien.wav   ""                                   s18-bien.mp4
enc fr-bien   s18-voz-bien.wav   "-af adelay=200|200"                 s18-tarde.mp4     # sonido 200 ms tarde
enc fr-bien   s18-voz-bien.wav   "-af atrim=start=0.16,asetpts=PTS-STARTPTS,apad" s18-pronto.mp4  # sonido 160 ms antes (118 ms netos: la boca ya iba 42 ms por delante)
enc fr-muneco s18-voz-bien.wav   ""                                   s18-muneco.mp4
enc fr-rapido s18-voz-rapido.wav ""                                   s18-rapido.mp4
ls -la s18-*.mp4
