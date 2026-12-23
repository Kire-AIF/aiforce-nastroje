# ZADANIE — AUDIO SAMPLER · ADVANCED

Štítok: **USEFUL** · Úroveň: **ADVANCED** · Kánon: `AIF_TOOLS.md` · Verzia zadania: 7

---

## Čo má nástroj robiť

Napíš okenný program **`sampler.py`** v Pythone pre Windows 11. Otvorí video alebo zvukový súbor, ukáže zvuk ako vlnu a používateľ si myšou označí úseky, vypočuje ich a uloží ako WAV, každý zvlášť alebo spojené do jedného. Hodí sa, keď človek miesto v nahrávke ešte len hľadá.

Pôvodný súbor program iba číta. Nič neposiela, nič nesťahuje a nepotrebuje admin práva. Nie je to zvukový editor: žiadne efekty, zmena výšky ani tempa.

## Technika

- Jeden súbor `sampler.py`, okno v `tkinter`, prehrávanie cez `winsound`. V `requirements.txt` je iba `numpy==2.5.5`. Potrebuje Python 3.12 alebo novší.
- Potrebuje FFmpeg. Keď chýba, program ukáže príkaz `winget install -e --id Gyan.FFmpeg` a skončí.
- Zvuk vytiahne FFmpeg do dočasného súboru (44 100 Hz, stereo, 16 bitov) a program ho číta po častiach (`numpy.memmap`), aby zvládol aj dlhý film. Mono nahrávka sa pri prevode na stereo nesmie stíšiť. Dočasné súbory zmaže pri zatvorení; čo ostane po páde, uprace pri ďalšom štarte a iné otvorené okno programu tým nenaruší.
- FFmpeg beží mimo hlavného vlákna: okno nezamrzne, ukáže „Načítavam…“ a neblikne čierna konzola.
- Po zavretí okna skončí aj proces v termináli.

## Okno

- **Menu Súbor:** Otvoriť · Uložiť úseky · Spojiť hotové súbory · Koniec. **Menu Úsek:** Prehrať · Slučka · Zastaviť · Odstrániť · Spojiť · Späť · Znova. **Menu Pomocník:** Ovládanie · O nástroji.
- **Tlačidlá** pod menu: Otvoriť · Prehrať · Slučka · Zastaviť · Odstrániť · Spojiť · Uložiť úseky. Majú ikony zo znakov písma.
- **Vlna:** ťahanie myšou vytvorí úsek, ťahanie za okraj ho upraví, klik ho vyberie. Koliesko približuje k miestu kurzora, posuvník posúva. Pod vlnou je časová os, počas prehrávania po vlne beží ryska.
- **Zoznam úsekov:** číslo, názov, začiatok, koniec, dĺžka. Ctrl a Shift vyberú viac úsekov. Názov, začiatok a koniec sa dajú prepísať aj ručne (`1:30`, `0:01:30.5`); zmena platí po Enteri aj po kliknutí inam.
- **Neuložené úseky:** pred zatvorením alebo otvorením iného súboru sa program opýta, či ich má zahodiť.
- **Klávesy:** medzerník prehrá alebo zastaví, `L` slučka, `Delete` odstráni vybrané úseky, `Ctrl+Z` vráti a `Ctrl+Y` zopakuje zmenu úsekov, `Ctrl+O` otvorí, `Ctrl+S` uloží. Pri písaní do poľa patria medzerník, `L` a `Delete` textu.

## Päť funkcií

1. **Slučka:** prehráva vybraný úsek dookola.
2. **Orezať ticho:** odstráni zo začiatku a konca úseku zvuk pod −45 dBFS a nechá 50 ms rezervu. Tichý úsek ostane celý.
3. **Vyrovnať hlasitosť:** priemerná hlasitosť (RMS) na −20 dBFS, špička najviac −1 dBFS. Tichý úsek (pod −60 dBFS) sa nezosilňuje.
4. **Jemný nábeh a dobeh:** 10 ms na oboch koncoch, aby strih neluskol.
5. **Účel výstupu:** *Hlas pre AI* (22 050 Hz, mono) alebo *Hudba* (44 100 Hz, stereo).

Funkcie 2–4 sú zaškrtávacie políčka, predvolene vypnuté, a platia pre všetky úseky. Predvolený účel je Hlas pre AI. Poradie spracovania: ticho → prevod podľa účelu → hlasitosť → nábeh a dobeh. **Prehrávanie a uloženie používajú to isté spracovanie: čo počuješ, to sa uloží.**

## Spojenie do jedného samplu

Vybrané úseky (alebo všetky) sa dajú spojiť do jedného súboru. Rovnako sa dajú spojiť hotové súbory z rôznych nahrávok. Obe cesty majú jedno okienko: poradie častí, pauza medzi nimi (predvolene 0,3 s, dá sa zmeniť aj vypnúť), názov, vypočutie a uloženie. Každá časť sa spracuje samostatne, potom sa časti poskladajú.

## Výstup

WAV, 16 bitov, vedľa pôvodného súboru: podľa názvu úseku, bez názvu `<meno>_sample_01.wav`, `_02`… Existujúci súbor sa nikdy neprepíše. Po uložení program povie, koľko súborov vzniklo a kde.

## Jazyk

Slovenčina alebo čeština podľa voľby pri spustení: prepínač `--jazyk sk|cs` (`cz` = `cs`), inak otázka v malom okne. Všetky texty sú v jednom bloku na začiatku. Pri štarte program overí, že oba jazyky majú rovnaké texty.

## Inštalácia

```powershell
winget install -e --id Gyan.FFmpeg; py -m pip install numpy==2.5.5
```

## Spustenie

```powershell
py .\sampler.py
```

## Hotovo, keď

- Uložený úsek má presne označené hranice a znie rovnako ako pri prehrávaní.
- Päť úsekov sa uloží naraz do piatich súborov, žiadny existujúci sa neprepíše.
- Spojený súbor má dĺžku častí a páuz spolu a znie rovnako ako pri vypočutí.
- Zmazaný úsek sa cez `Ctrl+Z` vráti s názvom aj hranicami.
- Okno reaguje aj pri načítaní dlhého filmu.
- Video bez zvuku a poškodený súbor skončia zrozumiteľnou vetou, nie pádom.
- Po zatvorení neostanú dočasné súbory a pôvodný súbor sa nezmenil.
- Komentáre sú po slovensky a kód je čitateľný.
