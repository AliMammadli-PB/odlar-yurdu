# Odlar Yurdu

Real Bakının üstündə əjdaha uçuşu. Windows üçün pulsuz oyun, bütün mənbə kodu buradadır.

![Küçə, gündüz](ejderha/sekiller/kuce_gunduz_2.2.jpg)
![Enli ekran](ejderha/sekiller/enli_ekran_2.2.jpg)
![Küçə, gecə](ejderha/sekiller/kuce_gece_2.2.jpg)

## Yüklə və oyna

1. [Son versiyanı yüklə: OdlarYurdu.exe](https://github.com/AliMammadli-PB/odlar-yurdu/raw/main/yukle/OdlarYurdu.exe)
2. Faylı aç. Quraşdırma yoxdur, bütün oyun bir faylın içindədir.
3. Windows "Windows protected your PC" yazsa: **More info**, sonra **Run anyway**. Səbəb faylın rəqəmsal imzasının olmamasıdır.

Windows 10 və ya 11 lazımdır. Yeni versiya çıxanda oyunun içindən yenilənir: **Ayarlar → Yeniləmə**.

## Düymələr

| Düymə | İş |
|---|---|
| `W` `A` `S` `D` | uçuş |
| `Boşluq` | yüksəl |
| `X` | şığı |
| `Shift` və ya sağ klik (basılı) | getdikcə sürətlən |
| Sol klik və ya `F` (basılı) | alov |
| `E` | alov topu |
| `R` | nərə |
| `C` / `T` | kamera / gecə və gündüz |
| `N` / `B` / `J` | növbəti / əvvəlki mahnı / dayandır |
| `V` (basılı) | yoldaşınla danış |
| `H` | ayarlar: bütün düymələri dəyişmək olur |

Öz mahnılarını (`.mp3`, `.ogg`, `.m4a`, `.wav`) exe-nin yanındakı `musiqi` qovluğuna at. İki nəfər birlikdə oynayanda hər ikisində eyni versiya olmalıdır.

## Mənbədən yığmaq

Python 3 və [Go](https://go.dev/dl/) 1.27 lazımdır. Linux və ya WSL-də:

```bash
cd ejderha
python3 build_exe.py          # src/ və build/ → exe/oyun/
bash exe/build.sh 2.2.1       # → exe/dist/OdlarYurdu.exe
```

Öz yeniləmə ünvanını qoymaq üçün: `YENILE_URL="https://.../versiya.json" bash exe/build.sh 2.2.1`. `python3 exe/burax.py 2.2.1 "nə dəyişdi"` hazır faylı `yukle` qovluğuna qoyur.

## Qovluqlar

| Qovluq | Nədir |
|---|---|
| `yukle` | hazır `OdlarYurdu.exe` və yeniləmə məlumatı |
| `ejderha/src` | oyunun kodu (JavaScript, three.js, WebGL2) |
| `ejderha/build` | hazır məlumat: şəhər, modellər, fasadlar, mahnılar |
| `ejderha/exe` | Windows pəncərəsi, yerli server, yeniləmə, LAN (Go) |
| `ejderha/blender` | abidə, maşın, gəmi və fasad modellərinin Blender skriptləri |
| `ejderha/musiqi_src` | mahnıların notları (Python → MIDI → ogg) |
| `ejderha/tools` | sınaq və şəkil skriptləri |
| `tools` | xəritə, bina və küçə şəkli məlumatını hazırlayan skriptlər |

`tools`, `ejderha/tools` və `ejderha/blender` skriptləri layihənin `/home/user/baku` ünvanında olduğunu gözləyir: `mkdir -p /home/user && ln -s "$PWD" /home/user/baku`. Oyunu yığmaq üçün onlar lazım deyil. Yüklənmiş xam xəritə və küçə şəkilləri (təxminən 1,6 GB) burada yoxdur, `tools` içindəki skriptlər onları mənbələrindən yükləyir. Mapillary üçün öz tokenin lazımdır: `MLY_TOK` dəyişəni token yazılmış faylı göstərir.

## Nə dəqiqdir, nə yox

Küçələr, binaların yeri və forması xəritədəndir. Mərtəbə, növ və divar rəngi mümkün olan yerdə küçə şəkillərindən oxunub (şəkillərin çoxu 2014–2015-ci ildəndir). Qalan binalarda mərtəbə təxminidir. Fasadlar binanın növünə görə qurulub, fotosurət deyil.

## Mənbələr və lisenziyalar

**Oyunu və məlumatını satmaq olmaz**: bina hündürlükləri yalnız qeyri-kommersiya istifadəsinə açıqdır. Hamısı [MENBELER.md](MENBELER.md) faylındadır.
