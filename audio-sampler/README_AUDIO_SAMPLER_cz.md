# AUDIO SAMPLER · EZ výroba samplů · Vystřihni si zvuk z videa nebo nahrávky

USEFUL nástroj AIForce · verze 1 · Windows 11 · slovensky a česky

Z videa nebo zvukového souboru vyrobí samply ve formátu WAV. Původní soubor jen čte. Nic neposílá, nic nestahuje a nepotřebuje admin práva.

| Verze | Kdy ji použít | Soubor |
|---|---|---|
| **BASIC** | Víš, od které do které sekundy zvuk chceš. | `sampler.ps1` |
| **ADVANCED** | Místo ještě hledáš, chceš více úseků nebo je spojit. | `sampler.py`, `requirements.txt` |

## BASIC

Instalace, jen jednou. Potom otevři nové okno PowerShellu.

```powershell
winget install -e --id Gyan.FFmpeg
```

Spuštění ve složce se skriptem:

```powershell
powershell -ExecutionPolicy Bypass -File .\sampler.ps1
```

Skript se zeptá na jazyk, soubor, začátek a konec. Soubor stačí přetáhnout myší do okna.

| Přepínač | Co dělá |
|---|---|
| `-Hudba` | WAV 44 100 Hz stereo. Bez něj 22 050 Hz mono (hlas pro AI). |
| `-Jazyk sk` / `-Jazyk cs` | Jazyk bez otázky. |
| `-Subor`, `-Od`, `-Do` | Jeden výřez bez otázek, např. `-Subor "D:\video.mp4" -Od 1:30 -Do 2:45`. Desetiny piš s tečkou. |

## ADVANCED

Potřebuje Python 3.12 nebo novější z python.org. Instalace, jen jednou. Potom otevři nové okno PowerShellu.

```powershell
winget install -e --id Gyan.FFmpeg; py -m pip install numpy==2.5.5
```

Spuštění ve složce s programem:

```powershell
py .\sampler.py
```

1. **Otevřít** video nebo zvuk.
2. Tažením myší po vlně označ úseky, vpravo jim dej název.
3. Mezerníkem si úsek poslechni. Zaškrtni, jestli chceš oříznout ticho, vyrovnat hlasitost nebo jemný náběh a doběh.
4. **Uložit úseky** uloží každý zvlášť, **Spojit** z nich udělá jeden soubor. Hotové soubory z různých nahrávek spojíš přes *Soubor › Spojit hotové soubory*.

Všechny klávesy jsou v menu *Nápověda › Ovládání*. Přepínač `--jazyk sk` nebo `--jazyk cs` vynechá otázku na jazyk.

## Kam se ukládá

Vedle původního souboru. Existující soubor se nikdy nepřepíše.

## Hranice (pravdivě)

- Není to zvukový editor: žádné efekty, čištění šumu, změna výšky ani tempa.
- Neoddělí hlas od hudby v pozadí.
- Otevře jen to, co přečte FFmpeg. Soubory chráněné proti kopírování ne.
- ADVANCED má najednou otevřenou jednu nahrávku a její zvuk si odkládá do dočasného souboru (asi 10 MB na minutu). Po zavření ho smaže.

## Čí je to zvuk

Používej nahrávky, na které máš právo. Na klonování hlasu použij vlastní hlas nebo hlas člověka, který s tím souhlasil.
