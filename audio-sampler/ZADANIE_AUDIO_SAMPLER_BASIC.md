# ZADANIE — AUDIO SAMPLER · BASIC

Štítok: **USEFUL** · Úroveň: **BASIC** · Kánon: `AIF_TOOLS.md` · Verzia zadania: 3

---

## Čo má nástroj robiť

Napíš jeden skript **`sampler.ps1`** pre **PowerShell 5.1** na Windows 11. Skript vyreže z videa alebo zvukového súboru úsek podľa času a uloží ho ako WAV. Hodí sa, keď človek vie, od ktorej do ktorej sekundy zvuk chce.

Pôvodný súbor skript iba číta. Nič neposiela, nič nesťahuje a nepotrebuje admin práva.

## Čo potrebuje

FFmpeg, voľný program na prácu so zvukom a videom. Inštaluje sa raz, potom treba otvoriť nové okno PowerShellu:

```powershell
winget install -e --id Gyan.FFmpeg
```

Keď `ffmpeg` alebo `ffprobe` chýba, skript ukáže tento príkaz a skončí. Sám nič neinštaluje.

## Priebeh

1. **Jazyk:** „1 = Slovensky, 2 = Cesky, Enter = 1“.
2. **Súbor:** cesta alebo súbor presunutý myšou do okna (odstráň úvodzovky). Prázdna odpoveď = koniec. Keď súbor neexistuje, je poškodený alebo nemá zvukovú stopu, povedz to a opýtaj sa znova.
3. Ukáž dĺžku súboru.
4. **Začiatok a koniec:** `90`, `1:30` alebo `0:01:30.5`, s desatinnou bodkou aj čiarkou. Prázdny začiatok = od začiatku, prázdny koniec = do konca.
5. Vyrež úsek, ukáž cestu k súboru a jeho dĺžku, ponúkni ďalší výrez z toho istého súboru.

Nezrozumiteľný čas, koniec pred začiatkom alebo začiatok za koncom súboru: jedna veta, čo je zle, a otázka znova.

## Prepínače

| Prepínač | Čo robí |
|---|---|
| `-Hudba` | WAV 44 100 Hz stereo. Bez neho 22 050 Hz mono (hlas pre AI). |
| `-Jazyk sk` / `cs` | Jazyk bez otázky (`cz` = `cs`). |
| `-Subor`, `-Od`, `-Do` | Jeden výrez bez otázok. Desatiny v prepínači píš s bodkou. Pri chybe skript skončí kódom 1. |

## Výstup

- WAV, 16 bitov, vedľa pôvodného súboru: `<meno>_sample_01.wav`, `_02`… Existujúci súbor sa nikdy neprepíše.
- Mono nahrávka sa pri prevode na stereo nesmie stíšiť.
- Vo FFmpegu daj `-ss` **za** `-i`: rez je potom presný aj pri starých videách.

## Pravidlá stavby

- PowerShell 5.1, žiadne moduly. Súbor **UTF-8 s BOM**. Texty do konzoly bez diakritiky.
- Všetky texty v jednom bloku na začiatku, slovensky a česky.
- Cesty cez `-LiteralPath`, aby fungovali medzery, diakritika aj hranaté zátvorky v mene súboru.
- Čísla pre FFmpeg vždy s desatinnou bodkou, bez ohľadu na nastavenie Windows.
- Komentáre po slovensky, kód čitateľný.

## Spustenie

```powershell
powershell -ExecutionPolicy Bypass -File .\sampler.ps1
```

## Hotovo, keď

- Výrez od 0:05 do 0:07,5 má dĺžku 2,5 sekundy a začína presne tam, kde má.
- Funguje súbor s medzerou, diakritikou a hranatými zátvorkami v mene.
- Video bez zvuku a chybne zadaný čas skončia zrozumiteľnou vetou, nie chybou skriptu.
- Pôvodný súbor sa nezmenil.
