# ZADÁNÍ — AUDIO SAMPLER · BASIC

Štítek: **USEFUL** · Úroveň: **BASIC** · Kánon: `AIF_TOOLS.md` · Verze zadání: 3

---

## Co má nástroj dělat

Napiš jeden skript **`sampler.ps1`** pro **PowerShell 5.1** na Windows 11. Skript vyřízne z videa nebo zvukového souboru úsek podle času a uloží ho jako WAV. Hodí se, když člověk ví, od které do které sekundy zvuk chce.

Původní soubor skript jen čte. Nic neposílá, nic nestahuje a nepotřebuje admin práva.

## Co potřebuje

FFmpeg, volný program na práci se zvukem a videem. Instaluje se jednou, potom je třeba otevřít nové okno PowerShellu:

```powershell
winget install -e --id Gyan.FFmpeg
```

Když `ffmpeg` nebo `ffprobe` chybí, skript ukáže tento příkaz a skončí. Sám nic neinstaluje.

## Průběh

1. **Jazyk:** „1 = Slovensky, 2 = Cesky, Enter = 1“.
2. **Soubor:** cesta nebo soubor přetažený myší do okna (odstraň uvozovky). Prázdná odpověď = konec. Když soubor neexistuje, je poškozený nebo nemá zvukovou stopu, řekni to a zeptej se znovu.
3. Ukaž délku souboru.
4. **Začátek a konec:** `90`, `1:30` nebo `0:01:30.5`, s desetinnou tečkou i čárkou. Prázdný začátek = od začátku, prázdný konec = do konce.
5. Vyřízni úsek, ukaž cestu k souboru a jeho délku, nabídni další výřez ze stejného souboru.

Nesrozumitelný čas, konec před začátkem nebo začátek za koncem souboru: jedna věta, co je špatně, a otázka znovu.

## Přepínače

| Přepínač | Co dělá |
|---|---|
| `-Hudba` | WAV 44 100 Hz stereo. Bez něj 22 050 Hz mono (hlas pro AI). |
| `-Jazyk sk` / `cs` | Jazyk bez otázky (`cz` = `cs`). |
| `-Subor`, `-Od`, `-Do` | Jeden výřez bez otázek. Desetiny v přepínači piš s tečkou. Při chybě skript skončí kódem 1. |

## Výstup

- WAV, 16 bitů, vedle původního souboru: `<jméno>_sample_01.wav`, `_02`… Existující soubor se nikdy nepřepíše.
- Mono nahrávka se při převodu na stereo nesmí ztišit.
- Ve FFmpegu dej `-ss` **za** `-i`: řez je potom přesný i u starých videí.

## Pravidla stavby

- PowerShell 5.1, žádné moduly. Soubor **UTF-8 s BOM**. Texty do konzole bez diakritiky.
- Všechny texty v jednom bloku na začátku, slovensky a česky.
- Cesty přes `-LiteralPath`, aby fungovaly mezery, diakritika i hranaté závorky ve jménu souboru.
- Čísla pro FFmpeg vždy s desetinnou tečkou, bez ohledu na nastavení Windows.
- Komentáře česky, kód čitelný.

## Spuštění

```powershell
powershell -ExecutionPolicy Bypass -File .\sampler.ps1
```

## Hotovo, když

- Výřez od 0:05 do 0:07,5 má délku 2,5 sekundy a začíná přesně tam, kde má.
- Funguje soubor s mezerou, diakritikou a hranatými závorkami ve jménu.
- Video bez zvuku a chybně zadaný čas skončí srozumitelnou větou, ne chybou skriptu.
- Původní soubor se nezměnil.
