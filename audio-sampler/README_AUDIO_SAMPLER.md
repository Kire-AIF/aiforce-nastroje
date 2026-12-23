# AUDIO SAMPLER · EZ výroba samplov · Vystrihni si zvuk z videa alebo nahrávky

USEFUL nástroj AIForce · verzia 1 · Windows 11 · slovensky a česky

Z videa alebo zvukového súboru vyrobí samply vo formáte WAV. Pôvodný súbor iba číta. Nič neposiela, nič nesťahuje a nepotrebuje admin práva.

| Verzia | Kedy ju použiť | Súbor |
|---|---|---|
| **BASIC** | Vieš, od ktorej do ktorej sekundy zvuk chceš. | `sampler.ps1` |
| **ADVANCED** | Miesto ešte hľadáš, chceš viac úsekov alebo ich spojiť. | `sampler.py`, `requirements.txt` |

## BASIC

Inštalácia, iba raz. Potom otvor nové okno PowerShellu.

```powershell
winget install -e --id Gyan.FFmpeg
```

Spustenie v zložke so skriptom:

```powershell
powershell -ExecutionPolicy Bypass -File .\sampler.ps1
```

Skript sa opýta na jazyk, súbor, začiatok a koniec. Súbor stačí presunúť myšou do okna.

| Prepínač | Čo robí |
|---|---|
| `-Hudba` | WAV 44 100 Hz stereo. Bez neho 22 050 Hz mono (hlas pre AI). |
| `-Jazyk sk` / `-Jazyk cs` | Jazyk bez otázky. |
| `-Subor`, `-Od`, `-Do` | Jeden výrez bez otázok, napr. `-Subor "D:\video.mp4" -Od 1:30 -Do 2:45`. Desatiny píš s bodkou. |

## ADVANCED

Potrebuje Python 3.12 alebo novší z python.org. Inštalácia, iba raz. Potom otvor nové okno PowerShellu.

```powershell
winget install -e --id Gyan.FFmpeg; py -m pip install numpy==2.5.5
```

Spustenie v zložke s programom:

```powershell
py .\sampler.py
```

1. **Otvoriť** video alebo zvuk.
2. Ťahaním myšou po vlne označ úseky, vpravo im daj názov.
3. Medzerníkom si úsek vypočuj. Zaškrtni, či chceš orezať ticho, vyrovnať hlasitosť alebo jemný nábeh a dobeh.
4. **Uložiť úseky** uloží každý zvlášť, **Spojiť** z nich urobí jeden súbor. Hotové súbory z rôznych nahrávok spojíš cez *Súbor › Spojiť hotové súbory*.

Všetky klávesy sú v menu *Pomocník › Ovládanie*. Prepínač `--jazyk sk` alebo `--jazyk cs` vynechá otázku na jazyk.

## Kam sa ukladá

Vedľa pôvodného súboru. Existujúci súbor sa nikdy neprepíše.

## Hranice (pravdivo)

- Nie je to zvukový editor: žiadne efekty, čistenie šumu, zmena výšky ani tempa.
- Neoddelí hlas od hudby v pozadí.
- Otvorí len to, čo prečíta FFmpeg. Súbory chránené proti kopírovaniu nie.
- ADVANCED má naraz otvorenú jednu nahrávku a jej zvuk si odkladá do dočasného súboru (asi 10 MB na minútu). Po zatvorení ho zmaže.

## Čí je to zvuk

Používaj nahrávky, na ktoré máš právo. Na klonovanie hlasu použi vlastný hlas alebo hlas človeka, ktorý s tým súhlasil.
