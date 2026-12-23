# yaz.sh ad.mid...  : MIDI -> wav -> səs səviyyəsi -16 LUFS -> ogg
for n in "$@";do n=${n%.mid}
fluidsynth -q -ni -g 0.6 -r 44100 -R 1 -C 1 -o synth.reverb.room-size=0.62 -o synth.reverb.level=0.6 -F $n.wav /usr/share/sounds/sf2/FluidR3_GM.sf2 $n.mid >/dev/null 2>&1
ffmpeg -hide_banner -nostats -loglevel error -y -i $n.wav -i crk.wav -filter_complex "[0:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=44100[a];[1:a]volume=0.55[b];[a][b]amix=inputs=2:duration=first,volume=2,alimiter=limit=0.95[o]" -map "[o]" -c:a libvorbis -q:a 4 ../build/musiqi/$n.ogg
ffmpeg -hide_banner -nostats -i ../build/musiqi/$n.ogg -af ebur128=framelog=quiet -f null - 2>&1 | grep -E " I:|Duration" | tr '\n' ' ';ls -la ../build/musiqi/$n.ogg | awk '{print $5,$9}'
done
