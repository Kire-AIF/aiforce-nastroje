# ZADÁNÍ — AUDIO SAMPLER · ADVANCED

Štítek: **USEFUL** · Úroveň: **ADVANCED** · Kánon: `AIF_TOOLS.md` · Verze zadání: 7

---

## Co má nástroj dělat

Napiš okenní program **`sampler.py`** v Pythonu pro Windows 11. Otevře video nebo zvukový soubor, ukáže zvuk jako vlnu a uživatel si myší označí úseky, poslechne si je a uloží jako WAV, každý zvlášť nebo spojené do jednoho. Hodí se, když člověk místo v nahrávce teprve hledá.

Původní soubor program jen čte. Nic neposílá, nic nestahuje a nepotřebuje admin práva. Není to zvukový editor: žádné efekty, změna výšky ani tempa.

## Technika

- Jeden soubor `sampler.py`, okno v `tkinter`, přehrávání přes `winsound`. V `requirements.txt` je jen `numpy==2.5.5`. Potřebuje Python 3.12 nebo novější.
- Potřebuje FFmpeg. Když chybí, program ukáže příkaz `winget install -e --id Gyan.FFmpeg` a skončí.
- Zvuk vytáhne FFmpeg do dočasného souboru (44 100 Hz, stereo, 16 bitů) a program ho čte po částech (`numpy.memmap`), aby zvládl i dlouhý film. Mono nahrávka se při převodu na stereo nesmí ztišit. Dočasné soubory smaže při zavření; co zůstane po pádu, uklidí při dalším startu a jiné otevřené okno programu tím nenaruší.
- FFmpeg běží mimo hlavní vlákno: okno nezamrzne, ukáže „Načítám…“ a neblikne černá konzole.
- Po zavření okna skončí i proces v terminálu.

## Okno

- **Menu Soubor:** Otevřít · Uložit úseky · Spojit hotové soubory · Konec. **Menu Úsek:** Přehrát · Smyčka · Zastavit · Odstranit · Spojit · Zpět · Znovu. **Menu Nápověda:** Ovládání · O nástroji.
- **Tlačítka** pod menu: Otevřít · Přehrát · Smyčka · Zastavit · Odstranit · Spojit · Uložit úseky. Mají ikony ze znaků písma.
- **Vlna:** tažení myší vytvoří úsek, tažení za okraj ho upraví, klik ho vybere. Kolečko přibližuje k místu kurzoru, posuvník posouvá. Pod vlnou je časová osa, během přehrávání po vlně běží ryska.
- **Seznam úseků:** číslo, název, začátek, konec, délka. Ctrl a Shift vyberou více úseků. Název, začátek a konec se dají přepsat i ručně (`1:30`, `0:01:30.5`); změna platí po Enteru i po kliknutí jinam.
- **Neuložené úseky:** před zavřením nebo otevřením jiného souboru se program zeptá, jestli je má zahodit.
- **Klávesy:** mezerník přehraje nebo zastaví, `L` smyčka, `Delete` odstraní vybrané úseky, `Ctrl+Z` vrátí a `Ctrl+Y` zopakuje změnu úseků, `Ctrl+O` otevře, `Ctrl+S` uloží. Při psaní do pole patří mezerník, `L` a `Delete` textu.

## Pět funkcí

1. **Smyčka:** přehrává vybraný úsek dokola.
2. **Oříznout ticho:** odstraní ze začátku a konce úseku zvuk pod −45 dBFS a nechá 50 ms rezervu. Tichý úsek zůstane celý.
3. **Vyrovnat hlasitost:** průměrná hlasitost (RMS) na −20 dBFS, špička nejvýš −1 dBFS. Tichý úsek (pod −60 dBFS) se nezesiluje.
4. **Jemný náběh a doběh:** 10 ms na obou koncích, aby střih nelupl.
5. **Účel výstupu:** *Hlas pro AI* (22 050 Hz, mono) nebo *Hudba* (44 100 Hz, stereo).

Funkce 2–4 jsou zaškrtávací políčka, ve výchozím stavu vypnutá, a platí pro všechny úseky. Výchozí účel je Hlas pro AI. Pořadí zpracování: ticho → převod podle účelu → hlasitost → náběh a doběh. **Přehrávání a uložení používají stejné zpracování: co slyšíš, to se uloží.**

## Spojení do jednoho samplu

Vybrané úseky (nebo všechny) se dají spojit do jednoho souboru. Stejně se dají spojit hotové soubory z různých nahrávek. Obě cesty mají jedno okénko: pořadí částí, pauza mezi nimi (výchozí 0,3 s, dá se změnit i vypnout), název, poslech a uložení. Každá část se zpracuje samostatně, potom se části poskládají.

## Výstup

WAV, 16 bitů, vedle původního souboru: podle názvu úseku, bez názvu `<jméno>_sample_01.wav`, `_02`… Existující soubor se nikdy nepřepíše. Po uložení program řekne, kolik souborů vzniklo a kde.

## Jazyk

Slovenština nebo čeština podle volby při spuštění: přepínač `--jazyk sk|cs` (`cz` = `cs`), jinak otázka v malém okně. Všechny texty jsou v jednom bloku na začátku. Při startu program ověří, že oba jazyky mají stejné texty.

## Instalace

```powershell
winget install -e --id Gyan.FFmpeg; py -m pip install numpy==2.5.5
```

## Spuštění

```powershell
py .\sampler.py
```

## Hotovo, když

- Uložený úsek má přesně označené hranice a zní stejně jako při přehrávání.
- Pět úseků se uloží najednou do pěti souborů, žádný existující se nepřepíše.
- Spojený soubor má délku částí a pauz dohromady a zní stejně jako při poslechu.
- Smazaný úsek se přes `Ctrl+Z` vrátí s názvem i hranicemi.
- Okno reaguje i při načítání dlouhého filmu.
- Video bez zvuku a poškozený soubor skončí srozumitelnou větou, ne pádem.
- Po zavření nezůstanou dočasné soubory a původní soubor se nezměnil.
- Komentáře jsou česky a kód je čitelný.
