r"""
AUDIO SAMPLER  ·  ADVANCED
------------------------------------------------------
USEFUL nástroj (AIForce). Otvorí video alebo zvukový súbor, ukáže
zvuk ako vlnu, používateľ si myšou označí úseky, vypočuje ich
a uloží naraz ako WAV vedľa pôvodného súboru.
Pôvodný súbor iba číta. Nič neposiela, nič nesťahuje.
Nepotrebuje admin práva. Nie je to zvukový editor.

Potrebuje FFmpeg a numpy. Inštalácia, iba raz:
    winget install -e --id Gyan.FFmpeg
    py -m pip install numpy==2.5.5

Spustenie:
    py .\sampler.py
    py .\sampler.py --jazyk cs      (cz sa berie ako cs)

Verzia: 1
"""

import argparse
import atexit
import collections
import ctypes
import functools
import itertools
import math
import os
import queue
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import wave
import winsound
import zlib
from tkinter import filedialog, font, messagebox, ttk

import numpy as np

# ============================================================================
#  TEXTY  –  všetko, čo používateľ vidí, v dvoch jazykoch
# ============================================================================
PRIKAZ_FFMPEG = 'winget install -e --id Gyan.FFmpeg'
JAZYKY = {'sk': 'Slovensky', 'cs': 'Česky'}
OTAZKA_JAZYK = 'Jazyk'
TEXTY_SA_LISIA = 'Texty sk a cs sa nezhodujú: {0}'

TEXTY = {
    'sk': {
        'nazov': 'AUDIO SAMPLER',
        'm_subor': 'Súbor',
        'm_otvorit': 'Otvoriť…',
        'm_ulozit': 'Uložiť úseky',
        'm_spojit_subory': 'Spojiť hotové súbory…',
        'm_koniec': 'Koniec',
        'm_usek': 'Úsek',
        'm_prehrat': 'Prehrať',
        'm_slucka': 'Slučka',
        'm_zastavit': 'Zastaviť',
        'm_odstranit': 'Odstrániť',
        'm_spojit': 'Spojiť…',
        'm_spat': 'Späť',
        'm_znova': 'Znova',
        'm_pomocnik': 'Pomocník',
        'm_ovladanie': 'Ovládanie',
        'm_o_nastroji': 'O nástroji',
        'k_medzernik': 'Medzerník',
        'f_ticho': 'Orezať ticho',
        'f_hlasitost': 'Vyrovnať hlasitosť',
        'f_nabeh': 'Jemný nábeh a dobeh',
        'ucel': 'Účel výstupu:',
        'ucel_hlas': 'Hlas pre AI (22 050 Hz, mono)',
        'ucel_hudba': 'Hudba (44 100 Hz, stereo)',
        's_nazov': 'Názov',
        's_zaciatok': 'Začiatok',
        's_koniec': 'Koniec',
        's_dlzka': 'Dĺžka',
        'vybrany': 'Vybraný úsek',
        'uvod': 'Otvor video alebo zvukový súbor: Súbor → Otvoriť (Ctrl+O)',
        'nacitavam': 'Načítavam… {0}',
        'stav_subor': '{0} · dĺžka {1} · úsekov: {2}',
        'rada': 'Označ úsek: ťahaj myšou po vlne.',
        'zahodit': 'Máš neuložené úseky. Naozaj ich chceš zahodiť?',
        'otvorit_titulok': 'Otvoriť video alebo zvuk',
        'typy_media': 'Video a zvuk',
        'typy_vsetko': 'Všetky súbory',
        'chyba_ffmpeg': 'Chýba FFmpeg. Nainštaluj ho týmto príkazom v PowerShelli a spusti program znova:\n\n{0}',
        'bez_zvuku': 'V tomto súbore sa nenašla zvuková stopa.',
        'poskodeny': 'Súbor sa nedá prečítať. Je poškodený alebo to nie je video ani zvuk.',
        'zly_cas': 'Času nerozumiem: {0}. Píš sekundy (90), min:sek (1:30) alebo hod:min:sek (0:01:30.5).',
        'zle_hranice': 'Koniec musí byť neskôr ako začiatok a oba musia ležať v súbore (dĺžka {0}).',
        'ziadny_usek': 'Najprv označ úsek: ťahaj myšou po vlne.',
        'vyber_usek': 'Najprv vyber úsek kliknutím.',
        'ulozene': 'Uložené súbory: {0}\nZložka: {1}',
        'chyba_ulozenia': 'Úseky sa nepodarilo uložiť: {0}',
        'chyba_prehratia': 'Úsek sa nepodarilo prehrať: {0}',
        'malo_pamate': 'Úsek je príliš dlhý na spracovanie. Rozdeľ ho na kratšie úseky.',
        'zly_nazov': 'Tento názov sa nedá použiť pre súbor: {0}',
        'malo_usekov': 'Na spojenie treba aspoň dva úseky.',
        'malo_suborov': 'Na spojenie treba aspoň dva súbory.',
        'subory_titulok': 'Vyber aspoň dva súbory na spojenie',
        'nejde_spojit': 'Súbor {0} sa nedá spojiť. {1}',
        'spojit_titulok': 'Spojiť',
        'b_vyssie': 'Vyššie',
        'b_nizsie': 'Nižšie',
        'pauza': 'Pauza medzi časťami',
        'sekund': 's',
        'zla_pauza': 'Pauza musí byť číslo od 0,05 do 10 sekúnd.',
        'dlzka_vysledku': 'Dĺžka výsledku: {0}',
        'b_vypocut': 'Vypočuť',
        'b_ulozit': 'Uložiť',
        'b_zrusit': 'Zrušiť',
        'ulozene_spojenie': 'Uložený súbor: {0}\nZložka: {1}',
        'chyba_spojenia': 'Spojenie sa nepodarilo uložiť: {0}',
        'chyba_vypocutia': 'Spojenie sa nepodarilo prehrať: {0}',
        'ovladanie_text': (
            'Myš na vlne\n'
            '  ťahanie – nový úsek\n'
            '  ťahanie za okraj úseku – úprava hranice\n'
            '  klik – výber úseku\n'
            '  koliesko – priblíženie k miestu kurzora\n'
            '  posuvník pod vlnou – posun\n'
            '  Ctrl/Shift + klik v zozname – výber viacerých úsekov\n\n'
            'Klávesy\n'
            '  medzerník – prehrať alebo zastaviť\n'
            '  L – slučka\n'
            '  Delete – odstrániť vybrané úseky\n'
            '  Ctrl+O – otvoriť súbor\n'
            '  Ctrl+S – uložiť úseky\n'
            '  Ctrl+Z – vrátiť poslednú zmenu úsekov\n'
            '  Ctrl+Y – zopakovať vrátenú zmenu\n\n'
            'Začiatok, koniec a názov vybraného úseku sa dajú prepísať v poliach pri zozname '
            '(1:30 alebo 0:01:30.5). Zmenu potvrdíš klávesom Enter alebo klikom inam, '
            'Escape vráti pôvodnú hodnotu.\n\n'
            'Spojiť poskladá vybrané úseky, inak všetky, do jedného súboru s pauzami medzi časťami.\n\n'
            'Zaškrtnuté funkcie platia pre všetky úseky. Čo počuješ, to sa uloží.'),
        'o_nastroji_text': (
            'AUDIO SAMPLER · ADVANCED · verzia 1\n\n'
            'Označ v nahrávke úseky, vypočuj si ich a ulož ich naraz ako WAV vedľa pôvodného súboru.\n\n'
            'Pôvodný súbor program iba číta. Nič neposiela, nič nesťahuje a nepotrebuje admin práva.\n\n'
            'Nie je to zvukový editor: žiadne efekty, zmena výšky ani tempa.\n\n'
            'Potrebuje FFmpeg.'),
    },
    'cs': {
        'nazov': 'AUDIO SAMPLER',
        'm_subor': 'Soubor',
        'm_otvorit': 'Otevřít…',
        'm_ulozit': 'Uložit úseky',
        'm_spojit_subory': 'Spojit hotové soubory…',
        'm_koniec': 'Konec',
        'm_usek': 'Úsek',
        'm_prehrat': 'Přehrát',
        'm_slucka': 'Smyčka',
        'm_zastavit': 'Zastavit',
        'm_odstranit': 'Odstranit',
        'm_spojit': 'Spojit…',
        'm_spat': 'Zpět',
        'm_znova': 'Znovu',
        'm_pomocnik': 'Nápověda',
        'm_ovladanie': 'Ovládání',
        'm_o_nastroji': 'O nástroji',
        'k_medzernik': 'Mezerník',
        'f_ticho': 'Oříznout ticho',
        'f_hlasitost': 'Vyrovnat hlasitost',
        'f_nabeh': 'Jemný náběh a doběh',
        'ucel': 'Účel výstupu:',
        'ucel_hlas': 'Hlas pro AI (22 050 Hz, mono)',
        'ucel_hudba': 'Hudba (44 100 Hz, stereo)',
        's_nazov': 'Název',
        's_zaciatok': 'Začátek',
        's_koniec': 'Konec',
        's_dlzka': 'Délka',
        'vybrany': 'Vybraný úsek',
        'uvod': 'Otevři video nebo zvukový soubor: Soubor → Otevřít (Ctrl+O)',
        'nacitavam': 'Načítám… {0}',
        'stav_subor': '{0} · délka {1} · úseků: {2}',
        'rada': 'Označ úsek: táhni myší po vlně.',
        'zahodit': 'Máš neuložené úseky. Opravdu je chceš zahodit?',
        'otvorit_titulok': 'Otevřít video nebo zvuk',
        'typy_media': 'Video a zvuk',
        'typy_vsetko': 'Všechny soubory',
        'chyba_ffmpeg': 'Chybí FFmpeg. Nainstaluj ho tímto příkazem v PowerShellu a spusť program znovu:\n\n{0}',
        'bez_zvuku': 'V tomto souboru se nenašla zvuková stopa.',
        'poskodeny': 'Soubor se nedá přečíst. Je poškozený nebo to není video ani zvuk.',
        'zly_cas': 'Času nerozumím: {0}. Piš sekundy (90), min:sek (1:30) nebo hod:min:sek (0:01:30.5).',
        'zle_hranice': 'Konec musí být později než začátek a oba musí ležet v souboru (délka {0}).',
        'ziadny_usek': 'Nejdřív označ úsek: táhni myší po vlně.',
        'vyber_usek': 'Nejdřív vyber úsek kliknutím.',
        'ulozene': 'Uložené soubory: {0}\nSložka: {1}',
        'chyba_ulozenia': 'Úseky se nepodařilo uložit: {0}',
        'chyba_prehratia': 'Úsek se nepodařilo přehrát: {0}',
        'malo_pamate': 'Úsek je příliš dlouhý na zpracování. Rozděl ho na kratší úseky.',
        'zly_nazov': 'Tento název se nedá použít pro soubor: {0}',
        'malo_usekov': 'Ke spojení jsou potřeba alespoň dva úseky.',
        'malo_suborov': 'Ke spojení jsou potřeba alespoň dva soubory.',
        'subory_titulok': 'Vyber alespoň dva soubory ke spojení',
        'nejde_spojit': 'Soubor {0} se nedá spojit. {1}',
        'spojit_titulok': 'Spojit',
        'b_vyssie': 'Výš',
        'b_nizsie': 'Níž',
        'pauza': 'Pauza mezi částmi',
        'sekund': 's',
        'zla_pauza': 'Pauza musí být číslo od 0,05 do 10 sekund.',
        'dlzka_vysledku': 'Délka výsledku: {0}',
        'b_vypocut': 'Poslechnout',
        'b_ulozit': 'Uložit',
        'b_zrusit': 'Zrušit',
        'ulozene_spojenie': 'Uložený soubor: {0}\nSložka: {1}',
        'chyba_spojenia': 'Spojení se nepodařilo uložit: {0}',
        'chyba_vypocutia': 'Spojení se nepodařilo přehrát: {0}',
        'ovladanie_text': (
            'Myš na vlně\n'
            '  tažení – nový úsek\n'
            '  tažení za okraj úseku – úprava hranice\n'
            '  klik – výběr úseku\n'
            '  kolečko – přiblížení k místu kurzoru\n'
            '  posuvník pod vlnou – posun\n'
            '  Ctrl/Shift + klik v seznamu – výběr více úseků\n\n'
            'Klávesy\n'
            '  mezerník – přehrát nebo zastavit\n'
            '  L – smyčka\n'
            '  Delete – odstranit vybrané úseky\n'
            '  Ctrl+O – otevřít soubor\n'
            '  Ctrl+S – uložit úseky\n'
            '  Ctrl+Z – vrátit poslední změnu úseků\n'
            '  Ctrl+Y – zopakovat vrácenou změnu\n\n'
            'Začátek, konec a název vybraného úseku se dají přepsat v polích u seznamu '
            '(1:30 nebo 0:01:30.5). Změnu potvrdíš klávesou Enter nebo kliknutím jinam, '
            'Escape vrátí původní hodnotu.\n\n'
            'Spojit poskládá vybrané úseky, jinak všechny, do jednoho souboru s pauzami mezi částmi.\n\n'
            'Zaškrtnuté funkce platí pro všechny úseky. Co slyšíš, to se uloží.'),
        'o_nastroji_text': (
            'AUDIO SAMPLER · ADVANCED · verze 1\n\n'
            'Označ v nahrávce úseky, poslechni si je a ulož je najednou jako WAV vedle původního souboru.\n\n'
            'Původní soubor program jen čte. Nic neposílá, nic nestahuje a nepotřebuje admin práva.\n\n'
            'Není to zvukový editor: žádné efekty, změna výšky ani tempa.\n\n'
            'Potřebuje FFmpeg.'),
    },
}

# ============================================================================
#  IKONY  –  znaky z písma Windows, spoločné pre oba jazyky
#  Kľúč je kľúč textu, pred ktorým ikona stojí. Znaky \ue… sú vlastné znaky
#  písma Segoe UI Symbol, editor ich nemusí ukázať.
# ============================================================================
PISMO_IKON = 'Segoe UI Symbol'
IKONY = {
    'm_otvorit': '\ue188',         # priečinok
    'm_prehrat': '▶',
    'm_slucka': '\ue1cd',          # šípka dookola
    'm_zastavit': '■',
    'm_odstranit': '\ue107',       # kôš
    'm_spojit': '\ue167',          # ohnivká reťaze
    'm_ulozit': '\ue105',          # disketa
    'ucel_hlas': '\ue1d6',         # mikrofón
    'ucel_hudba': '♫',
    'b_vypocut': '▶',
}

# ============================================================================
#  NASTAVENIE ZVUKU
# ============================================================================
VZORKOVANIE = 44100            # s touto frekvenciou program pracuje vnútri
KANALY = 2
MONO_NA_STEREO = 'pan=stereo|FL=FL+FC|FR=FR+FC'  # filter FFmpegu: mono do oboch kanálov bez zmeny hlasitosti
PLNY_ROZSAH = 32768.0          # 0 dBFS pri 16 bitoch
PRAH_TICHA_DB = -45.0          # orezanie ticha: čo je tichšie, odstráni sa z okrajov
REZERVA_TICHA_S = 0.050        # koľko ticha ostane pred zvukom a za ním
CIEL_RMS_DB = -20.0            # vyrovnanie: priemerná hlasitosť
STROP_SPICKY_DB = -1.0         # vyrovnanie: najvyššia povolená špička
PRAH_TICHEHO_USEKU_DB = -60.0  # tichší úsek sa nezosilňuje
NABEH_S = 0.010                # jemný nábeh a dobeh
PAUZA_S = 0.3                  # spojenie: predvolená pauza medzi časťami
PAUZA_OD_S, PAUZA_DO_S = 0.05, 10.0     # spojenie: povolená pauza
PRIPONA_SPOJENIA = '_spojene'  # predvolený názov spojeného súboru: <meno zdroja>_spojene
UCELY = {'hlas': (22050, 1), 'hudba': (44100, 2)}   # účel → (frekvencia, kanály)
BLOK = 512                     # prehľad vlny: jedna dvojica (dolu, hore) na 512 vzoriek
PRIPONY = ('*.mp4 *.mkv *.avi *.mov *.webm *.wmv *.mpg *.mpeg *.flv *.m4v *.ts '
           '*.mp3 *.wav *.flac *.ogg *.m4a *.aac *.wma *.opus')

# Ktoré funkcie sú zapnuté: ticho, hlasitosť a nábeh sú áno/nie, účel je 'hlas' alebo 'hudba'.
Nastavenie = collections.namedtuple('Nastavenie', 'ticho hlasitost nabeh ucel')


class ChybaSuboru(Exception):
    """Súbor sa nedá použiť. Nesie kľúč textu, ktorý to používateľovi povie."""


# ============================================================================
#  ČAS A TEXTY
# ============================================================================

def over_texty():
    """Pri štarte overí, že oba jazyky majú rovnaké texty aj rovnaké miesta na doplnenie."""
    sk, cs = TEXTY['sk'], TEXTY['cs']
    rozdiel = sorted(set(sk) ^ set(cs))
    for kluc in sorted(set(sk) & set(cs)):
        if sorted(re.findall(r'\{\d\}', sk[kluc])) != sorted(re.findall(r'\{\d\}', cs[kluc])):
            rozdiel.append(kluc)
    if rozdiel:
        raise SystemExit(TEXTY_SA_LISIA.format(', '.join(rozdiel)))


def citaj_cas(text):
    """Text s časom (90, 1:30, 0:01:30.5) prevedie na sekundy. Nezrozumiteľný čas vráti ako None."""
    t = text.strip().replace(',', '.')
    if not re.fullmatch(r'(\d+:){0,2}\d+(\.\d+)?', t):
        return None
    sek = 0.0
    for cast in t.split(':'):
        sek = sek * 60 + float(cast)
    return sek


def pis_cas(sek, desatiny=3):
    """Sekundy zapíše ako m:ss.mmm, od hodiny vyššie ako h:mm:ss.mmm."""
    diely = int(round(sek * 10 ** desatiny))
    cele, zlomok = divmod(diely, 10 ** desatiny)
    hod, zvysok = divmod(cele, 3600)
    minuty, sekundy = divmod(zvysok, 60)
    text = f'{hod}:{minuty:02d}:{sekundy:02d}' if hod else f'{minuty}:{sekundy:02d}'
    if desatiny:
        text += f'.{zlomok:0{desatiny}d}'
    return text


def citaj_pauzu(text):
    """Pauzu v sekundách (0,3 alebo 0.3) prevedie na číslo. Nezrozumiteľnú alebo nepovolenú vráti ako None."""
    t = text.strip().replace(',', '.')
    if not re.fullmatch(r'\d+(\.\d+)?', t) or not PAUZA_OD_S <= float(t) <= PAUZA_DO_S:
        return None
    return float(t)


def uprav_nazov(text):
    """Názov bez medzier na okrajoch a bez napísanej koncovky .wav. Prázdny text = bez názvu.
    Názov, z ktorého Windows nedovolí urobiť súbor, vráti ako None."""
    nazov = re.sub(r'(\s*\.wav)+$', '', text.strip(), flags=re.IGNORECASE)
    zaklad = nazov.split('.')[0].rstrip()           # vyhradené je aj CON.nieco
    if (re.search(r'[<>:"/\\|?*\x00-\x1f]', nazov) or nazov.endswith('.') or len(nazov) > 240 or
            re.fullmatch(r'CON|PRN|AUX|NUL|CONIN\$|CONOUT\$|(COM|LPT)[1-9¹²³]', zaklad, re.IGNORECASE)):
        return None
    return nazov


def zorad_podla_mena(cesty):
    """Súbory zoradí podľa mena tak ako Prieskumník: slovo_2 je pred slovo_10."""
    porovnaj = ctypes.windll.shlwapi.StrCmpLogicalW
    return sorted(cesty, key=functools.cmp_to_key(
        lambda a, b: porovnaj(os.path.basename(a), os.path.basename(b))))


# ============================================================================
#  ZVUK  –  funkcie bez okna (dajú sa skúšať samostatne)
# ============================================================================

def db_na_hodnotu(db):
    """Hladinu v dBFS prevedie na hodnotu 16-bitovej vzorky."""
    return PLNY_ROZSAH * 10 ** (db / 20)


def spusti(prikaz, procesy=None, stop=None):
    """Spustí FFmpeg bez čiernej konzoly a počká naň. Vráti (kód, výstup)."""
    if stop is not None and stop.is_set():
        raise ChybaSuboru('poskodeny')
    proces = subprocess.Popen(prikaz, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW)
    if procesy is not None:
        procesy.append(proces)      # aby ho okno pri zatvorení vedelo ukončiť
    vystup = proces.communicate()[0]
    return proces.returncode, vystup


def vytiahni_zvuk(zdroj, ciel, procesy=None, stop=None):
    """Zvuk zo súboru zapíše do dočasného súboru: 44 100 Hz, stereo, 16 bitov, bez hlavičky.
    Zdroj iba číta. Súbor bez zvuku alebo poškodený súbor skončí výnimkou ChybaSuboru."""
    kod, vystup = spusti(['ffprobe', '-v', 'error', '-select_streams', 'a:0',
                          '-show_entries', 'stream=channels', '-of', 'csv=p=0', '-i', zdroj], procesy, stop)
    if kod != 0:
        raise ChybaSuboru('poskodeny')
    if not vystup.strip():
        raise ChybaSuboru('bez_zvuku')
    # Samotné „-ac 2“ by mono nahrávku stíšilo o 3 dB, preto sa jej kanál skopíruje do oboch strán.
    mono = ['-af', MONO_NA_STEREO] if vystup.split()[0] == b'1' else []
    kod, _ = spusti(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', zdroj, '-map', '0:a:0', *mono,
                     '-f', 's16le', '-acodec', 'pcm_s16le',
                     '-ar', str(VZORKOVANIE), '-ac', str(KANALY), ciel], procesy, stop)
    velkost = os.path.getsize(ciel) if os.path.exists(ciel) else 0
    if kod != 0 or velkost < KANALY * 2:
        raise ChybaSuboru('poskodeny')


def otvor_zvuk(cesta):
    """Dočasný súbor so zvukom sprístupní ako pole (vzorky, kanály). Číta sa po častiach z disku."""
    vzoriek = os.path.getsize(cesta) // (KANALY * 2)
    return np.memmap(cesta, dtype='<i2', mode='r', shape=(vzoriek, KANALY))


def zavri_zvuk(zvuk):
    """Uvoľní dočasný súbor, aby sa dal zmazať. Pole sa potom už nesmie použiť."""
    mapa = getattr(zvuk, '_mmap', None)
    if mapa is not None:
        mapa.close()


def vypocitaj_prehlad(zvuk, stop=None):
    """Pre každých 512 vzoriek zapíše najnižšiu a najvyššiu hodnotu.
    Z prehľadu sa kreslí vlna dlhého filmu bez čítania celého súboru."""
    pocet = -(-len(zvuk) // BLOK)
    dolu = np.zeros(pocet, dtype=np.int16)
    hore = np.zeros(pocet, dtype=np.int16)
    krok = BLOK * 2048
    for zac in range(0, len(zvuk), krok):
        if stop is not None and stop.is_set():
            break
        kus = np.asarray(zvuk[zac:zac + krok])
        cele = len(kus) // BLOK
        blok = zac // BLOK
        if cele:
            bloky = kus[:cele * BLOK].reshape(cele, BLOK * KANALY)
            dolu[blok:blok + cele] = bloky.min(axis=1)
            hore[blok:blok + cele] = bloky.max(axis=1)
        if len(kus) > cele * BLOK:
            dolu[blok + cele] = kus[cele * BLOK:].min()
            hore[blok + cele] = kus[cele * BLOK:].max()
    return dolu, hore


def stlpce_vlny(zvuk, prehlad, zac, kon, sirka):
    """Pre výrez [zac, kon) vráti (x, dolu, hore): čo sa má nakresliť na šírku `sirka` bodov."""
    rozsah = kon - zac
    if rozsah <= 0 or sirka <= 0:
        prazdne = np.zeros(0)
        return prazdne, prazdne, prazdne
    if rozsah >= sirka * BLOK * 2:
        # ďaleký pohľad: stačí prehľad
        b0 = zac // BLOK
        b1 = min(len(prehlad[0]), -(-kon // BLOK))
        hrany = np.arange(sirka) * (b1 - b0) // sirka
        return (np.arange(sirka),
                np.minimum.reduceat(prehlad[0][b0:b1], hrany),
                np.maximum.reduceat(prehlad[1][b0:b1], hrany))
    kus = np.asarray(zvuk[zac:kon])
    dolu, hore = kus.min(axis=1), kus.max(axis=1)
    if rozsah <= sirka:
        # veľké priblíženie: každá vzorka je jeden bod
        return np.arange(rozsah) * (sirka / rozsah), dolu, hore
    hrany = np.arange(sirka) * rozsah // sirka
    return np.arange(sirka), np.minimum.reduceat(dolu, hrany), np.maximum.reduceat(hore, hrany)


def _dolny_priepust(dlzka=95, hranica_hz=10000.0):
    """Filter pred prevodom na 22 050 Hz: prepustí zvuk do 10 kHz, vyššie tóny odstráni,
    aby sa po vynechaní každej druhej vzorky nevrátili ako falošné tóny."""
    n = np.arange(dlzka) - (dlzka - 1) / 2
    podiel = hranica_hz / VZORKOVANIE
    vahy = 2 * podiel * np.sinc(2 * podiel * n) * np.blackman(dlzka)
    return (vahy / vahy.sum()).astype(np.float32)


FILTER = _dolny_priepust()


def na_polovicnu_frekvenciu(mono):
    """44 100 Hz → 22 050 Hz: prefiltruje a nechá každú druhú vzorku."""
    pol = len(FILTER) // 2
    okraj = np.zeros(pol + 1, dtype=np.float32)
    doplnene = np.concatenate((okraj[:pol], mono, okraj))
    pocet = (len(mono) + 1) // 2
    von = np.zeros(pocet, dtype=np.float32)
    for j, vaha in enumerate(FILTER):
        von += vaha * doplnene[j:j + 2 * pocet:2]
    return von


def _rms(x):
    """Priemerná hlasitosť (RMS) cez všetky kanály, počítaná po častiach."""
    sucet = 0.0
    for zac in range(0, len(x), 1 << 20):
        kus = x[zac:zac + (1 << 20)].astype(np.float64)
        sucet += float(np.sum(kus * kus))
    return math.sqrt(sucet / x.size)


def spracuj_usek(zvuk, zac, kon, nast):
    """Z označeného úseku [zac, kon) vyrobí hotové vzorky.
    Poradie: ticho → prevod podľa účelu → hlasitosť → nábeh a dobeh.
    Vráti (vzorky, frekvencia, zac, kon); zac a kon sú hranice po orezaní ticha."""
    zac, kon = max(0, int(zac)), min(len(zvuk), int(kon))
    x = np.asarray(zvuk[zac:kon], dtype=np.float32)      # kópia, počíta sa v jednotkách 16-bitovej vzorky

    # 1. Orezať ticho: od prvej po poslednú hlasnú vzorku, s rezervou. Tichý úsek ostane celý.
    if nast.ticho and len(x):
        hlasne = np.flatnonzero(np.abs(x).max(axis=1) >= db_na_hodnotu(PRAH_TICHA_DB))
        if hlasne.size:
            rezerva = int(round(REZERVA_TICHA_S * VZORKOVANIE))
            od = max(0, int(hlasne[0]) - rezerva)
            po = min(len(x), int(hlasne[-1]) + 1 + rezerva)
            x = x[od:po]
            zac, kon = zac + od, zac + po

    # 2. Prevod podľa účelu. Hlasitosť a nábeh sa potom počítajú už na tom, čo pôjde do súboru.
    frekvencia, kanaly = UCELY[nast.ucel]
    if kanaly == 1:
        x = na_polovicnu_frekvenciu(x.mean(axis=1))[:, None]

    # 3. Vyrovnať hlasitosť: jedno zosilnenie pre celý úsek, špička ho obmedzí. Tichý úsek sa nezosilňuje.
    if nast.hlasitost and len(x):
        rms = _rms(x)
        if rms >= db_na_hodnotu(PRAH_TICHEHO_USEKU_DB):
            spicka = float(np.abs(x).max())
            zisk = min(db_na_hodnotu(CIEL_RMS_DB) / rms, math.floor(db_na_hodnotu(STROP_SPICKY_DB)) / spicka)
            x *= np.float32(zisk)

    # 4. Jemný nábeh a dobeh: rovnomerne z nuly a do nuly. Krátky úsek si 10 ms skráti na svoju polovicu.
    if nast.nabeh and len(x):
        dlzka = NABEH_S * frekvencia            # 441 vzoriek pri 44 100 Hz, 220,5 pri 22 050 Hz
        if 2 * math.ceil(dlzka) > len(x):
            dlzka = len(x) // 2
        pocet = math.ceil(dlzka)
        if pocet:
            rampa = (np.arange(pocet, dtype=np.float32) / np.float32(dlzka))[:, None]
            x[:pocet] *= rampa
            x[-pocet:] *= rampa[::-1]

    vzorky = np.clip(np.rint(x), -32768, 32767).astype('<i2')
    return vzorky, frekvencia, zac, kon


def vyrob_wav(zvuk, zac, kon, nast, subor):
    """Jediná cesta od označeného úseku k WAV. Volá ju prehrávanie aj uloženie:
    čo počuješ, to sa uloží. Vráti hranice úseku po orezaní ticha."""
    vzorky, frekvencia, zac, kon = spracuj_usek(zvuk, zac, kon, nast)
    zapis_wav(subor, frekvencia, [vzorky])
    return zac, kon


def zapis_wav(subor, frekvencia, kusy):
    """Hotové vzorky zapíše kus za kusom do jedného WAV."""
    with wave.open(subor, 'wb') as zapis:
        zapis.setnchannels(kusy[0].shape[1])
        zapis.setsampwidth(2)
        zapis.setframerate(frekvencia)
        for kus in kusy:
            zapis.writeframes(kus.tobytes())


def poskladaj(casti, frekvencia, pauza):
    """Spracované časti dá za sebou a medzi ne vloží digitálne ticho (pauza v sekundách, 0 = tesne za sebou).
    Z tohto zoznamu kusov sa počíta dĺžka výsledku, vypočutie aj uloženie: čo počuješ, to sa uloží."""
    ticho = np.zeros((int(round(pauza * frekvencia)), casti[0].shape[1]), dtype='<i2')
    kusy = [casti[0]]
    for cast in casti[1:]:
        kusy += [ticho, cast]
    return kusy


def mena_suborov(zlozka, nazov):
    """Mená pre pomenovaný súbor: <názov>.wav, a keď existuje, <názov>_02.wav, _03…"""
    yield os.path.join(zlozka, f'{nazov}.wav')
    for cislo in itertools.count(2):
        yield os.path.join(zlozka, f'{nazov}_{cislo:02d}.wav')


def zapis_novy(mena, zapis):
    """Vytvorí súbor s prvým voľným menom a naplní ho funkciou `zapis`. Existujúci súbor nikdy neprepíše.
    Vráti cestu nového súboru."""
    for cesta in mena:
        try:
            subor = open(cesta, 'xb')           # 'x' = iba nový súbor, existujúci ostane nedotknutý
        except FileExistsError:
            continue
        break
    try:
        with subor:
            zapis(subor)
    except BaseException:
        _zmaz(cesta)                            # nedokončený súbor nenecháme ležať
        raise
    return cesta


def uloz_useky(zvuk, useky, nast, zdroj):
    """Uloží úseky (začiatok, koniec, názov) vedľa pôvodného súboru: s názvom ako <názov>.wav,
    bez názvu ako <meno>_sample_01.wav, _02… Vráti zoznam nových súborov."""
    zaklad = os.path.splitext(zdroj)[0]
    cislovane = (f'{zaklad}_sample_{cislo:02d}.wav' for cislo in itertools.count(1))
    cesty = []
    for zac, kon, nazov in useky:
        mena = mena_suborov(os.path.dirname(zdroj), nazov) if nazov else cislovane
        cesty.append(zapis_novy(mena, lambda subor: vyrob_wav(zvuk, zac, kon, nast, subor)))
    return cesty


def _zmaz(cesta):
    """Zmaže súbor, ak existuje a dá sa zmazať."""
    try:
        os.remove(cesta)
    except OSError:
        pass


# ============================================================================
#  DOČASNÉ SÚBORY
#  Každé okno má v TEMP zložku audio_sampler_xxxx a vedľa nej zámok
#  audio_sampler_xxxx.zamok, ktorý drží otvorený, kým beží. Windows otvorený
#  súbor nedovolí zmazať, a keď program spadne, zámok sám uvoľní. Podľa toho
#  sa pri štarte pozná, ktorá zložka je opustená.
# ============================================================================
PREDPONA_DOCASNYCH = 'audio_sampler_'
PRIPONA_ZAMKU = '.zamok'


def nova_docasna_zlozka():
    """Vytvorí zámok a až potom zložku s rovnakým menom. Vráti (zložka, otvorený zámok)."""
    while True:
        zamok, cesta = tempfile.mkstemp(prefix=PREDPONA_DOCASNYCH, suffix=PRIPONA_ZAMKU)
        zlozka = cesta[:-len(PRIPONA_ZAMKU)]
        try:
            os.mkdir(zlozka)
            return zlozka, zamok
        except FileExistsError:                 # meno je obsadené, skúsi sa ďalšie
            os.close(zamok)
            _zmaz(cesta)


def zrus_docasnu_zlozku(zlozka, zamok):
    """Zmaže zložku okna a až potom uvoľní a zmaže jej zámok."""
    shutil.rmtree(zlozka, ignore_errors=True)
    try:
        os.close(zamok)
    except OSError:
        pass                                    # zámok je už zatvorený
    _zmaz(zlozka + PRIPONA_ZAMKU)


def uprac_docasne():
    """Pri štarte zmaže zložky, ktoré ostali po násilnom ukončení programu.
    Zložku so zámkom, ktorý sa nedá zmazať, používa iné bežiace okno: tá ostane."""
    temp = tempfile.gettempdir()
    try:
        mena = [meno for meno in os.listdir(temp) if meno.startswith(PREDPONA_DOCASNYCH)]
    except OSError:
        return
    for meno in mena:
        cesta = os.path.join(temp, meno)
        if meno.endswith(PRIPONA_ZAMKU):
            if not os.path.isdir(cesta[:-len(PRIPONA_ZAMKU)]):
                _zmaz(cesta)                    # zámok bez zložky; živému oknu sa zmazať nedá
            continue
        if not os.path.isdir(cesta):
            continue
        try:
            os.remove(cesta + PRIPONA_ZAMKU)
        except FileNotFoundError:
            pass                                # zložka bez zámku: ostala po staršej verzii
        except OSError:
            continue                            # zámok drží bežiace okno
        shutil.rmtree(cesta, ignore_errors=True)


# ============================================================================
#  OKNO
# ============================================================================
FARBA_POZADIE = '#1b1f24'
FARBA_VLNA = '#7fb4e6'
FARBA_STRED = '#39424c'
FARBA_USEK = '#2b4a3a'
FARBA_VYBRANY = '#47765a'
FARBA_HRANA = '#8fd1a5'
FARBA_HRANA_VYBRANA = '#f1f0a0'
FARBA_RYSKA = '#ff6b5e'
FARBA_OS = '#aab4be'
KROKY_OSI = (0.001, 0.002, 0.005, 0.01, 0.02, 0.05, 0.1, 0.2, 0.5, 1, 2, 5, 10, 15, 30,
             60, 120, 300, 600, 900, 1800, 3600, 7200)


def nakresli_ikony(koren, vyska):
    """Znaky z IKONY prevedie na obrázky v pamäti: rovnaká veľkosť písma, rovnaká plocha, znak v jej strede.
    Tlačidlo vie mať iba jedno písmo a žiadne nemá naraz ikony aj písmená č, ř, ť. Takto text ostáva
    v bežnom písme a ikony sú rovnaké na každom počítači. Znak, ktorý písmo nemá, sa vynechá."""
    sirka = round(vyska * 1.2)                  # najširšia ikona (reťaz) je širšia ako výška riadku
    gdi = ctypes.WinDLL('gdi32')
    gdi.CreateCompatibleDC.restype = gdi.CreateFontW.restype = gdi.SelectObject.restype = ctypes.c_void_p
    dc = ctypes.c_void_p(gdi.CreateCompatibleDC(None))
    pismo = ctypes.c_void_p(gdi.CreateFontW(-round(vyska * 0.8), 0, 0, 0, 400, 0, 0, 0, 1, 0, 0, 0, 0, PISMO_IKON))
    povodne = ctypes.c_void_p(gdi.SelectObject(dc, pismo))
    bez_zmeny = (ctypes.c_short * 8)(0, 1, 0, 0, 0, 0, 0, 1)        # MAT2: znak sa neotáča ani nezväčšuje
    farba = [zlozka >> 8 for zlozka in koren.winfo_rgb('SystemButtonText')]
    ikony = {}
    for kluc, znak in IKONY.items():
        poradie = ctypes.c_ushort()
        gdi.GetGlyphIndicesW(dc, znak, 1, ctypes.byref(poradie), 1)
        if poradie.value == 0xFFFF:
            continue                            # radšej tlačidlo bez ikony ako prázdny štvorček
        miery = (ctypes.c_int * 5)()            # GLYPHMETRICS: šírka a výška znaku v bodoch, ďalej poloha
        velkost = gdi.GetGlyphOutlineW(dc, ord(znak), 6, miery, 0, None, bez_zmeny)     # 6 = krytie 0 až 64
        body = (ctypes.c_ubyte * velkost)()
        gdi.GetGlyphOutlineW(dc, ord(znak), 6, miery, velkost, body, bez_zmeny)
        krytie = np.frombuffer(body, dtype=np.uint8).reshape(miery[1], -1)[:vyska, :min(miery[0], sirka)]
        v, s = krytie.shape
        hore, vlavo = (vyska - v) // 2, (sirka - s) // 2
        obraz = np.zeros((vyska, sirka, 4), dtype=np.uint8)         # červená, zelená, modrá, krytie
        obraz[..., :3] = farba
        obraz[hore:hore + v, vlavo:vlavo + s, 3] = krytie.astype(int) * 255 // 64
        ikony[kluc] = tk.PhotoImage(master=koren, data=_png(obraz))
    gdi.SelectObject(dc, povodne)
    gdi.DeleteObject(pismo)
    gdi.DeleteDC(dc)
    return ikony


def _png(obraz):
    """Body (výška, šírka, 4) zapíše ako PNG v pamäti; iba tak Tk dostane hladké okraje ikon."""
    def blok(druh, data):
        return struct.pack('>I', len(data)) + druh + data + struct.pack('>I', zlib.crc32(druh + data))
    hlavicka = struct.pack('>IIBBBBB', obraz.shape[1], obraz.shape[0], 8, 6, 0, 0, 0)
    riadky = b''.join(b'\0' + riadok.tobytes() for riadok in obraz)
    return b'\x89PNG\r\n\x1a\n' + blok(b'IHDR', hlavicka) + blok(b'IDAT', zlib.compress(riadky)) + blok(b'IEND', b'')


def poradie_useku(usek):
    """Úseky sú zoradené podľa začiatku, pri rovnakom začiatku podľa konca."""
    return usek[0], usek[1]


class Okno:
    VYSKA_OSI = 24      # pás s časovou osou pod vlnou
    CHYT = 6            # ako blízko okraja úseku (v bodoch) sa myš chytí hranice
    KLIK_INAM = 'KlikInam'      # značka prvkov, na ktorých klik potvrdí prepísané polia

    def __init__(self, koren, jazyk):
        self.koren = koren
        self.t = TEXTY[jazyk]
        self.docasne, self.zamok = nova_docasna_zlozka()
        atexit.register(self._zrus_docasne)     # poistka, keby okno neskončilo riadne

        self.zdroj = None           # cesta k pôvodnému súboru
        self.zvuk = None            # pole (vzorky, kanály) nad dočasným súborom
        self.zvuk_subor = None      # dočasný súbor so zvukom
        self.prehlad = None         # (dolu, hore) po blokoch
        self.useky = []             # [začiatok, koniec, názov], hranice vo vzorkách, zoradené podľa začiatku
        self.ulozene_useky = []     # úseky pri poslednom uložení; iné úseky = neuložené
        self.vybrany = None         # poradie naposledy kliknutého úseku: hrá sa a je v poliach
        self.pribrane = []          # úseky vybrané v zozname spolu s ním (Ctrl, Shift)
        self.kliknuty = None        # riadok zoznamu, na ktorý sa práve kliklo
        self.v_poliach = None       # úsek, ktorého hodnoty sú v poliach; jemu patrí aj prepísaný text
        self.texty_poli = ['', '', '']      # texty polí, ako ich vyplnil program; iný text = zmena
        self.zruseny_klik = False   # posledný klik sa zrušil pre neplatnú hodnotu v poli
        self.kroky_spat = []        # zmeny úsekov: (úseky pred zmenou, úseky po nej, úsek, ktorého sa týkala)
        self.kroky_znova = []       # vrátené zmeny, ktoré sa dajú zopakovať
        self.zaznam = []            # úseky po poslednej zaznamenanej zmene
        self.v_zac, self.v_kon = 0.0, 1.0   # viditeľný výrez vlny vo vzorkách
        self.tah = None             # rozrobené ťahanie myšou
        self.hra = None             # čo sa práve prehráva
        self.po_ryske = None        # naplánovaný ďalší posun rysky
        self.po_nacitani = None     # naplánovaný ďalší pohľad na načítanie
        self.fronta = queue.Queue() # správy z vlákna, ktoré načítava súbor
        self.procesy = []           # bežiace procesy FFmpegu
        self.stop = threading.Event()
        self.vlakno = None
        self.nacitava = None        # dočasný súbor, ktorý sa práve plní
        self.poradie = 0            # čísla dočasných súborov
        self.spojenie = None        # otvorené okienko Spojiť
        self.zatvorene = False

        self._postav()
        self.obnov_stav()

    # ---- stavba okna --------------------------------------------------------

    def _postav(self):
        t, k = self.t, self.koren
        k.title(t['nazov'])
        k.protocol('WM_DELETE_WINDOW', self.zavri)

        lista = tk.Menu(k, tearoff=0)
        m = tk.Menu(lista, tearoff=0)
        m.add_command(label=t['m_otvorit'], accelerator='Ctrl+O', command=lambda: self._vykonaj(self.otvor))
        m.add_command(label=t['m_ulozit'], accelerator='Ctrl+S', command=lambda: self._vykonaj(self.uloz))
        m.add_command(label=t['m_spojit_subory'], command=lambda: self._vykonaj(self.spoj_subory))
        m.add_separator()
        m.add_command(label=t['m_koniec'], command=self.zavri)
        lista.add_cascade(label=t['m_subor'], menu=m)
        m = tk.Menu(lista, tearoff=0)
        m.add_command(label=t['m_prehrat'], accelerator=t['k_medzernik'],
                      command=lambda: self._vykonaj(self.prehraj))
        m.add_command(label=t['m_slucka'], accelerator='L', command=lambda: self._vykonaj(self.prehraj, slucka=True))
        m.add_command(label=t['m_zastavit'], accelerator=t['k_medzernik'],
                      command=lambda: self._vykonaj(self.zastav))
        m.add_command(label=t['m_odstranit'], accelerator='Delete', command=lambda: self._vykonaj(self.odstran))
        m.add_command(label=t['m_spojit'], command=lambda: self._vykonaj(self.spoj_useky))
        m.add_separator()
        m.add_command(label=t['m_spat'], accelerator='Ctrl+Z', command=self.spat)
        m.add_command(label=t['m_znova'], accelerator='Ctrl+Y', command=lambda: self._vykonaj(self.znova))
        lista.add_cascade(label=t['m_usek'], menu=m)
        m = tk.Menu(lista, tearoff=0)
        for kluc, text in (('m_ovladanie', 'ovladanie_text'), ('m_o_nastroji', 'o_nastroji_text')):
            m.add_command(label=t[kluc], command=lambda titul=t[kluc], text=t[text]:
                          self._vykonaj(messagebox.showinfo, titul, text, parent=k))
        lista.add_cascade(label=t['m_pomocnik'], menu=m)
        k.config(menu=lista)

        # tlačidlá pod menu: tie isté texty a funkcie ako v menu, navyše s ikonou
        pismo = font.nametofont('TkDefaultFont')
        self.ikony = nakresli_ikony(k, pismo.metrics('linespace'))
        tlacidla = ttk.Frame(k, padding=(8, 6, 8, 0))
        tlacidla.pack(fill='x')
        for kluc, prikaz in (('m_otvorit', self.otvor), ('m_prehrat', self.prehraj),
                             ('m_slucka', lambda: self.prehraj(slucka=True)), ('m_zastavit', self.zastav),
                             ('m_odstranit', self.odstran), ('m_spojit', self.spoj_useky),
                             ('m_ulozit', self.uloz)):
            ttk.Button(tlacidla, text=t[kluc], **self.ikona(kluc), takefocus=0,
                       command=lambda p=prikaz: self._z_tlacidla(p)).pack(side='left', padx=(0, 6))

        # funkcie 2–4 a účel výstupu
        self.p_ticho = tk.BooleanVar(value=False)
        self.p_hlasitost = tk.BooleanVar(value=False)
        self.p_nabeh = tk.BooleanVar(value=False)
        self.p_ucel = tk.StringVar(value='hlas')
        volby = ttk.Frame(k, padding=(8, 6))
        volby.pack(fill='x')
        for text, premenna in ((t['f_ticho'], self.p_ticho), (t['f_hlasitost'], self.p_hlasitost),
                               (t['f_nabeh'], self.p_nabeh)):
            ttk.Checkbutton(volby, text=text, variable=premenna, takefocus=0).pack(side='left', padx=(0, 14))
        ttk.Separator(volby, orient='vertical').pack(side='left', fill='y', padx=(0, 14))
        ttk.Label(volby, text=t['ucel']).pack(side='left', padx=(0, 8))
        for kluc, hodnota in (('ucel_hlas', 'hlas'), ('ucel_hudba', 'hudba')):
            ttk.Radiobutton(volby, text=t[kluc], **self.ikona(kluc), variable=self.p_ucel, value=hodnota,
                            takefocus=0).pack(side='left', padx=(0, 12))

        # najmenšia šírka: najširší z oboch riadkov sa musí zmestiť celý
        k.update_idletasks()
        najmenej = max(tlacidla.winfo_reqwidth(), volby.winfo_reqwidth())
        k.minsize(najmenej, 440)
        k.geometry(f'{max(int(k.winfo_screenwidth() * 0.62), najmenej)}x{int(k.winfo_screenheight() * 0.6)}')

        # stavový riadok a zoznam sa ukladajú odspodu, vlna dostane zvyšok okna
        self.stav = tk.StringVar()
        ttk.Label(k, textvariable=self.stav, padding=(8, 4), anchor='w').pack(side='bottom', fill='x')

        dolu = ttk.Frame(k, padding=(8, 6))
        dolu.pack(side='bottom', fill='x')
        ttk.Style(k).configure('Treeview', rowheight=int(pismo.metrics('linespace') * 1.5))
        self.zoznam = ttk.Treeview(dolu, columns=('c', 'n', 'z', 'k', 'd'), show='headings', height=6,
                                   selectmode='extended')
        for stlpec, text, sirka in (('c', '#', 50), ('n', t['s_nazov'], 150), ('z', t['s_zaciatok'], 100),
                                    ('k', t['s_koniec'], 100), ('d', t['s_dlzka'], 100)):
            self.zoznam.heading(stlpec, text=text)
            self.zoznam.column(stlpec, width=sirka, anchor='center')
        self.zoznam.pack(side='left', fill='x', expand=True)
        zvisly = ttk.Scrollbar(dolu, orient='vertical', command=self.zoznam.yview)
        zvisly.pack(side='left', fill='y')
        self.zoznam.configure(yscrollcommand=zvisly.set)
        self.zoznam.bind('<<TreeviewSelect>>', self._vyber_zo_zoznamu)
        self.zoznam.bind('<ButtonPress-1>', self._klik_v_zozname)

        polia = ttk.LabelFrame(dolu, text=t['vybrany'], padding=(10, 6))
        polia.pack(side='right', fill='y', padx=(12, 0), before=self.zoznam)    # v úzkom okne sa zúži zoznam
        self.p_zac, self.p_kon, self.p_nazov = tk.StringVar(), tk.StringVar(), tk.StringVar()
        self.polia = []
        for riadok, (text, premenna) in enumerate(((t['s_zaciatok'], self.p_zac), (t['s_koniec'], self.p_kon),
                                                   (t['s_nazov'], self.p_nazov))):
            ttk.Label(polia, text=text).grid(row=riadok, column=0, sticky='w', pady=3, padx=(0, 8))
            pole = ttk.Entry(polia, textvariable=premenna, width=14, state='disabled')
            pole.grid(row=riadok, column=1, pady=3)
            pole.bind('<Return>', self.prepis_hranice)
            pole.bind('<KP_Enter>', self.prepis_hranice)
            pole.bind('<Escape>', lambda e: self._vrat_pole())
            pole.bind('<<NextWindow>>', lambda e: self._opust_polia(e.widget.tk_focusNext()))       # Tab
            pole.bind('<<PrevWindow>>', lambda e: self._opust_polia(e.widget.tk_focusPrev()))       # Shift+Tab
            self.polia.append(pole)

        self.posuvnik = ttk.Scrollbar(k, orient='horizontal', command=self._posun)
        self.posuvnik.pack(side='bottom', fill='x', padx=8)
        self.platno = tk.Canvas(k, background=FARBA_POZADIE, highlightthickness=0, height=260)
        self.platno.pack(fill='both', expand=True, padx=8)
        self.platno.bind('<Configure>', lambda e: self.kresli())
        self.platno.bind('<ButtonPress-1>', self._mys_dole)
        self.platno.bind('<B1-Motion>', self._mys_tah)
        self.platno.bind('<ButtonRelease-1>', self._mys_hore)
        self.platno.bind('<Motion>', self._mys_pohyb)
        self.platno.bind('<MouseWheel>', self._koliesko)

        # klávesy; pri písaní do poľa patria medzerník, L a Delete poľu
        k.bind('<space>', lambda e: self.pise() or self._vykonaj(self.prehraj_alebo_zastav))
        for kluc in ('<Key-l>', '<Key-L>'):
            k.bind(kluc, lambda e: self.pise() or self._vykonaj(self.prehraj, slucka=True))
        k.bind('<Delete>', lambda e: self.pise() or self._vykonaj(self.odstran))
        for kluc in ('<Control-o>', '<Control-O>'):
            k.bind(kluc, lambda e: self._vykonaj(self.otvor))
        for kluc in ('<Control-s>', '<Control-S>'):
            k.bind(kluc, lambda e: self._vykonaj(self.uloz))
        for kluc in ('<Control-z>', '<Control-Z>'):
            k.bind(kluc, lambda e: self.spat())
        for kluc in ('<Control-y>', '<Control-Y>'):
            k.bind(kluc, lambda e: self._vykonaj(self.znova))

        # klik kamkoľvek mimo prepísaného poľa ho potvrdí skôr, než naň zareaguje samotný prvok
        k.bind_class(self.KLIK_INAM, '<ButtonPress-1>', self._klik_inam)
        # kým trvá zrušený klik, návrat myši na tlačidlo by ho inak znova stlačil
        k.bind_class(self.KLIK_INAM, '<Button1-Enter>', lambda e: 'break' if self.zruseny_klik else None)
        prvky = [k]
        for prvok in prvky:
            prvky += [w for w in prvok.winfo_children() if not isinstance(w, tk.Menu)]
            if prvok is not self.zoznam:        # zoznam má vlastné poradie krokov, pozri _klik_v_zozname
                prvok.bindtags((self.KLIK_INAM, *prvok.bindtags()))

    def ikona(self, kluc):
        """Nastavenie tlačidla s ikonou pred textom; bez ikony ostane iba text."""
        return {'image': self.ikony[kluc], 'compound': 'left'} if kluc in self.ikony else {}

    def _vykonaj(self, prikaz, *co, **ako):
        """Príkaz z menu alebo z klávesu: najprv potvrdí prepísané polia, pri neplatnej hodnote sa nevykoná.
        Počas ťahania myšou nerobí nič: úsek, ktorý sa práve ťahá, nesmie zmiznúť."""
        if self.tah is None and self.potvrd_polia():
            prikaz(*co, **ako)

    def _klik_inam(self, udalost):
        """Klik na iný prvok potvrdí prepísané polia; pri neplatnej hodnote sa klik zruší."""
        vysledok = self._opust_polia(udalost.widget)
        self.zruseny_klik = vysledok == 'break'
        return vysledok

    def _opust_polia(self, kam):
        """Pred prechodom na iný prvok (klik, Tab) potvrdí prepísané polia; 'break' = prechod sa ruší.
        Začiatok a Koniec sú dvojica: pri prechode medzi nimi sa nič nekontroluje, časy sa posúdia
        spolu, až keď používateľ opustí obe polia. Klik do toho istého poľa iba presunie kurzor."""
        casy = self.polia[:2]
        ostava = casy if kam in casy else [kam]
        if all(pole in ostava for pole in self._prepisane_polia()) or self.potvrd_polia():
            return None
        return 'break'

    def _z_tlacidla(self, prikaz):
        """Klik na tlačidlo: vykoná príkaz a fokus vráti vlne, aby medzerník ďalej prehrával a zastavoval.
        Počas ťahania myšou nerobí nič, rovnako ako menu a klávesy."""
        if self.tah is not None:
            return
        try:
            prikaz()
        finally:
            if self.spojenie is None:           # otvorené okienko Spojiť si fokus necháva
                self.platno.focus_set()

    def pise(self):
        """Áno, keď je kurzor v poli na písanie."""
        try:
            return isinstance(self.koren.focus_get(), tk.Entry)
        except KeyError:
            return False

    def nastavenie(self):
        return Nastavenie(self.p_ticho.get(), self.p_hlasitost.get(), self.p_nabeh.get(), self.p_ucel.get())

    def oznam(self, text):
        """Jedna zrozumiteľná veta v malom okne."""
        messagebox.showwarning(self.t['nazov'], text, parent=self.koren)

    def obnov_stav(self, text=None):
        if text is None and self.zdroj:
            text = self.t['stav_subor'].format(os.path.basename(self.zdroj),
                                               pis_cas(len(self.zvuk) / VZORKOVANIE, 1), len(self.useky))
            if not self.useky:
                text += ' · ' + self.t['rada']
        self.stav.set(text or '')

    def _smie_zahodit(self):
        """Pred zatvorením a pred otvorením iného súboru: neuložené úseky zahodí iba so súhlasom.
        Neuložené = aspoň jeden úsek existuje a úseky sú iné ako pri poslednom uložení."""
        if not self.useky or [tuple(usek) for usek in self.useky] == self.ulozene_useky:
            return True
        return messagebox.askyesno(self.t['nazov'], self.t['zahodit'], icon='warning', default='no',
                                   parent=self.koren)

    # ---- načítanie súboru -----------------------------------------------------

    def otvor(self):
        if self.vlakno is not None:
            return
        cesta = filedialog.askopenfilename(parent=self.koren, title=self.t['otvorit_titulok'],
                                           filetypes=[(self.t['typy_media'], PRIPONY),
                                                      (self.t['typy_vsetko'], '*.*')])
        if cesta and self._smie_zahodit():      # na neuložené úseky sa pýta až po výbere súboru
            self.nacitaj(os.path.normpath(cesta))

    def nacitaj(self, cesta):
        """Zvuk vytiahne FFmpeg vo vlastnom vlákne, okno zatiaľ reaguje."""
        if self.vlakno is not None:
            return
        self.poradie += 1
        self.nacitava = os.path.join(self.docasne, f'zvuk_{self.poradie}.pcm')
        self.vlakno = threading.Thread(target=self._nacitaj_v_pozadi, args=(cesta, self.nacitava), daemon=True)
        self.vlakno.start()
        self._sleduj_nacitanie()

    def _nacitaj_v_pozadi(self, cesta, docasny):
        """Beží mimo hlavného vlákna. Okna sa nedotýka, výsledok pošle frontou."""
        try:
            vytiahni_zvuk(cesta, docasny, self.procesy, self.stop)
            zvuk = otvor_zvuk(docasny)
            prehlad = vypocitaj_prehlad(zvuk, self.stop)
            self.fronta.put(('hotovo', cesta, docasny, zvuk, prehlad))
        except ChybaSuboru as chyba:
            self.fronta.put(('chyba', chyba.args[0]))
        except Exception:
            self.fronta.put(('chyba', 'poskodeny'))

    def _nacitaj_casti_v_pozadi(self, casti):
        """Beží mimo hlavného vlákna: zvuk každého súboru (súbor, dočasný súbor) vytiahne zvlášť.
        Prvý nepoužiteľný súbor ukončí všetko."""
        for cesta, docasny in casti:
            self.nacitava = docasny             # stavový riadok ukazuje, koľko je z neho hotové
            try:
                vytiahni_zvuk(cesta, docasny, self.procesy, self.stop)
            except Exception as chyba:
                for _, zvysok in casti:
                    _zmaz(zvysok)
                self.fronta.put(('chyba', chyba.args[0] if isinstance(chyba, ChybaSuboru) else 'poskodeny', cesta))
                return
        self.fronta.put(('casti', casti))

    def _sleduj_nacitanie(self):
        """Hlavné vlákno sa pravidelne pozrie, či je načítanie hotové. Hotové počká, kým používateľ pustí myš:
        nová nahrávka by úsek, ktorý sa práve ťahá, zmazala."""
        if self.tah is not None:
            self.po_nacitani = self.koren.after(150, self._sleduj_nacitanie)
            return
        try:
            sprava = self.fronta.get_nowait()
        except queue.Empty:
            try:
                hotovo = os.path.getsize(self.nacitava) / (VZORKOVANIE * KANALY * 2)
            except OSError:
                hotovo = 0
            self.obnov_stav(self.t['nacitavam'].format(pis_cas(hotovo, 0)))
            if self.zvuk is None:
                self.kresli()
            self.po_nacitani = self.koren.after(150, self._sleduj_nacitanie)
            return
        self.po_nacitani = None
        self.vlakno.join()
        self.vlakno = None
        docasny, self.nacitava = self.nacitava, None
        self.procesy.clear()
        if sprava[0] == 'hotovo':
            self._prevezmi(*sprava[1:])
            return
        if sprava[0] == 'chyba':
            _zmaz(docasny)
        self.obnov_stav()
        self.kresli()
        if sprava[0] == 'casti':
            self._spoj_nacitane(sprava[1])
        elif len(sprava) == 3:                  # súbor na spojenie: veta povie aj jeho meno
            self.oznam(self.t['nejde_spojit'].format(os.path.basename(sprava[2]), self.t[sprava[1]]))
        else:
            self.oznam(self.t[sprava[1]])

    def _prevezmi(self, cesta, docasny, zvuk, prehlad):
        """Nový súbor je načítaný: predošlý sa uvoľní a jeho úseky zmiznú."""
        self.zastav()
        self._uvolni_zvuk()
        self.zdroj, self.zvuk, self.zvuk_subor, self.prehlad = cesta, zvuk, docasny, prehlad
        self.useky, self.ulozene_useky, self.vybrany, self.pribrane = [], [], None, []
        self.kroky_spat, self.kroky_znova, self.zaznam = [], [], []
        self.v_zac, self.v_kon = 0.0, float(len(zvuk))
        self.koren.title(f"{self.t['nazov']} – {os.path.basename(cesta)}")
        self.obnov_zoznam()
        self.kresli()

    def _uvolni_zvuk(self):
        if self.zvuk is not None:
            zvuk, self.zvuk, self.prehlad = self.zvuk, None, None
            zavri_zvuk(zvuk)
            _zmaz(self.zvuk_subor)

    # ---- kreslenie --------------------------------------------------------------

    def _rozmery(self):
        return max(2, self.platno.winfo_width()), max(2 + self.VYSKA_OSI, self.platno.winfo_height())

    def x_na_vzorku(self, x):
        return self.v_zac + x / self._rozmery()[0] * (self.v_kon - self.v_zac)

    def vzorka_na_x(self, vzorka):
        return (vzorka - self.v_zac) / (self.v_kon - self.v_zac) * self._rozmery()[0]

    def kresli(self):
        """Prekreslí vlnu, úseky a časovú os."""
        c = self.platno
        c.delete('all')
        sirka, vyska = self._rozmery()
        if self.zvuk is None:
            text = self.stav.get() if self.vlakno is not None else self.t['uvod']
            c.create_text(sirka / 2, vyska / 2, text=text, fill=FARBA_OS)
            self.posuvnik.set(0, 1)
            return
        vyska_vlny = vyska - self.VYSKA_OSI
        stred = vyska_vlny / 2
        c.create_line(0, stred, sirka, stred, fill=FARBA_STRED)
        x, dolu, hore = stlpce_vlny(self.zvuk, self.prehlad, int(self.v_zac), int(math.ceil(self.v_kon)), sirka)
        if len(x):
            mierka = (stred - 4) / PLNY_ROZSAH
            body = np.empty(len(x) * 4)
            body[0::4] = x
            body[1::4] = stred - hore * mierka
            body[2::4] = x
            body[3::4] = stred - dolu * mierka
            c.create_line(*body.tolist(), fill=FARBA_VLNA)
        self._kresli_os(sirka, vyska_vlny)
        self.kresli_useky()
        self.posuvnik.set(self.v_zac / len(self.zvuk), self.v_kon / len(self.zvuk))

    def _kresli_os(self, sirka, vrch):
        c = self.platno
        c.create_line(0, vrch, sirka, vrch, fill=FARBA_STRED)
        sek_na_bod = (self.v_kon - self.v_zac) / VZORKOVANIE / sirka
        krok = next((k for k in KROKY_OSI if k / sek_na_bod >= 110), KROKY_OSI[-1])
        desatiny = 0 if krok >= 1 else 1 if krok >= 0.1 else 2 if krok >= 0.01 else 3
        znacka = math.ceil(self.v_zac / VZORKOVANIE / krok)
        while znacka * krok * VZORKOVANIE <= self.v_kon:
            x = self.vzorka_na_x(znacka * krok * VZORKOVANIE)
            c.create_line(x, vrch, x, vrch + 5, fill=FARBA_OS)
            c.create_text(x + 4, vrch + 5, anchor='nw', text=pis_cas(znacka * krok, desatiny), fill=FARBA_OS)
            znacka += 1

    def kresli_useky(self):
        """Prekreslí iba úseky: pri ťahaní myšou netreba počítať vlnu znova."""
        c = self.platno
        c.delete('usek')
        if self.zvuk is None:
            return
        sirka, vyska = self._rozmery()
        vrch = vyska - self.VYSKA_OSI
        vybrane = self.vybrane()
        for poradie, (zac, kon, _) in enumerate(self.useky):
            x0, x1 = self.vzorka_na_x(zac), self.vzorka_na_x(kon)
            if x1 < 0 or x0 > sirka:
                continue
            vybrany = poradie in vybrane
            lavy = max(x0, -2)
            c.create_rectangle(lavy, 0, min(x1, sirka + 2), vrch, outline='',
                               fill=FARBA_VYBRANY if vybrany else FARBA_USEK, tags=('usek', 'plocha'))
            for x in (x0, x1):
                c.create_line(x, 0, x, vrch, fill=FARBA_HRANA_VYBRANA if vybrany else FARBA_HRANA,
                              tags=('usek', 'popredie'))
            c.create_text(lavy + 5, 4, anchor='nw', text=str(poradie + 1),
                          fill=FARBA_HRANA_VYBRANA if vybrany else FARBA_HRANA, tags=('usek', 'popredie'))
        c.tag_lower('plocha')
        c.tag_raise('popredie')
        c.tag_raise('ryska')

    # ---- zoznam úsekov ------------------------------------------------------------

    def obnov_zoznam(self):
        """Zoznam, polia a stavový riadok podľa aktuálnych úsekov."""
        zoznam = self.zoznam
        zoznam.delete(*zoznam.get_children())
        for poradie, (zac, kon, nazov) in enumerate(self.useky):
            zoznam.insert('', 'end', iid=str(poradie),
                          values=(poradie + 1, nazov, pis_cas(zac / VZORKOVANIE), pis_cas(kon / VZORKOVANIE),
                                  pis_cas((kon - zac) / VZORKOVANIE)))
        if self.vybrany is not None:
            zoznam.selection_set([str(poradie) for poradie in self.vybrane()])
            zoznam.focus(str(self.vybrany))     # od neho počíta výber so Shiftom
            zoznam.see(str(self.vybrany))
        self._obnov_polia()
        if self.vlakno is None:
            self.obnov_stav()

    def _obnov_polia(self):
        """Do polí dá hodnoty vybraného úseku; prepísaný a nepotvrdený text tým zahodí.
        Bez vybraného úseku sú polia neaktívne."""
        if self.vybrany is None:
            self.v_poliach, self.texty_poli = None, ['', '', '']
        else:
            self.v_poliach = self.useky[self.vybrany]
            zac, kon, nazov = self.v_poliach
            self.texty_poli = [pis_cas(zac / VZORKOVANIE), pis_cas(kon / VZORKOVANIE), nazov]
        for premenna, text in zip((self.p_zac, self.p_kon, self.p_nazov), self.texty_poli):
            premenna.set(text)
        if self.vybrany is None and self.koren.focus_lastfor() in self.polia:
            self.platno.focus_set()             # v neaktívnom poli by kurzor blokoval medzerník, L a Delete
        for pole in self.polia:
            pole.state(['disabled' if self.vybrany is None else '!disabled'])

    def _vrat_pole(self):
        """Escape: prepísanému poľu vráti poslednú platnú hodnotu. Prednosť má pole s kurzorom,
        potom druhý rozpísaný čas. Áno = bolo čo vrátiť."""
        prepisane, kurzor = self._prepisane_polia(), self.koren.focus_lastfor()
        for pole in [kurzor] if kurzor in prepisane else prepisane:
            pole.delete(0, 'end')
            pole.insert(0, self.texty_poli[self.polia.index(pole)])
        return bool(prepisane)

    def vybrane(self):
        """Poradia všetkých vybraných úsekov."""
        return [i for i, usek in enumerate(self.useky)
                if i == self.vybrany or any(usek is iny for iny in self.pribrane)]

    def _klik_v_zozname(self, udalost):
        """Zapamätá si kliknutý riadok. Výber zmení až zoznam sám, preto sa číta o chvíľu neskôr.
        Prepísané polia zapíše hneď, ale riadky preusporiada až po výbere: pod myšou musí ostať
        ten úsek, na ktorý sa kliklo."""
        prepisane = self._prepisane_polia()
        if not self.potvrd_polia(zorad=False):
            return 'break'
        self.kliknuty = self.zoznam.identify_row(udalost.y)
        self.koren.after_idle(self._po_kliku_s_prepisom if prepisane else self._vyber_zo_zoznamu)

    def _po_kliku_s_prepisom(self):
        self._vyber_zo_zoznamu()
        pohlad = self.zoznam.yview()[0]
        self._zorad(None if self.vybrany is None else self.useky[self.vybrany])
        self.zoznam.yview_moveto(pohlad)        # zoznam pod myšou neodskočí

    def _vyber_zo_zoznamu(self, _udalost=None):
        """Prevezme výber zo zoznamu. Prehrať, Slučka a polia pracujú s naposledy kliknutým úsekom;
        keď ho Ctrl + klik z výberu vyňal, ostáva predošlý, inak posledný vybraný."""
        kliknuty, self.kliknuty = self.kliknuty, None
        oznacene = [int(riadok) for riadok in self.zoznam.selection() if int(riadok) < len(self.useky)]
        poradie = next((i for i in (int(kliknuty) if kliknuty else None, self.vybrany) if i in oznacene),
                       oznacene[-1] if oznacene else None)
        if poradie == self.vybrany and oznacene == self.vybrane():
            return
        self.vybrany, self.pribrane = poradie, [self.useky[i] for i in oznacene]
        self._obnov_polia()
        self.kresli_useky()

    def _zorad(self, usek=None):
        """Zoradí úseky podľa začiatku a vyberie ten, s ktorým sa práve pracovalo."""
        self.useky.sort(key=poradie_useku)
        if usek is not None:
            self.vybrany = next(i for i, u in enumerate(self.useky) if u is usek)
        self.obnov_zoznam()
        self.kresli_useky()

    def _prepisane_polia(self):
        """Polia, v ktorých je iný text, než tam dal program."""
        return [pole for pole, text in zip(self.polia, self.texty_poli) if pole.get() != text]

    def _precitaj_polia(self):
        """Texty polí prevedie na [začiatok, koniec, názov]. Keď sa to nedá, vráti vetu, prečo."""
        usek = self.v_poliach
        nove = []
        for text, povodna in ((self.p_zac.get(), usek[0]), (self.p_kon.get(), usek[1])):
            if text.strip() == pis_cas(povodna / VZORKOVANIE):
                nove.append(povodna)            # neprepísané pole: hranica ostáva na vzorku presne
                continue
            sek = citaj_cas(text)
            if sek is None:
                return self.t['zly_cas'].format(text)
            nove.append(int(round(sek * VZORKOVANIE)))
        if not 0 <= nove[0] < nove[1] <= len(self.zvuk):
            return self.t['zle_hranice'].format(pis_cas(len(self.zvuk) / VZORKOVANIE))
        nazov = uprav_nazov(self.p_nazov.get())
        if nazov is None:
            return self.t['zly_nazov'].format(self.p_nazov.get().strip())
        return [*nove, nazov]

    def potvrd_polia(self, zorad=True):
        """Prepísaný text polí zapíše do úseku, pri ktorom bol napísaný. Áno = môže sa pokračovať.
        Neplatný text povie jednou vetou, vráti poslednú platnú hodnotu a akcia, ktorá potvrdenie
        vyvolala, sa nevykoná; jej druhý pokus už prejde."""
        if self.v_poliach is None or not self._prepisane_polia():
            return True
        usek, nove = self.v_poliach, self._precitaj_polia()
        if isinstance(nove, str):
            self._obnov_polia()                 # ešte pred vetou, aby sa nemohla zopakovať
            self.oznam(nove)
            return False
        usek[:] = nove
        self._zapis_krok(usek)
        if zorad:
            self._zorad(usek)
        return True

    def prepis_hranice(self, _udalost=None):
        """Enter v poli: potvrdí ho a vráti sa do vlny."""
        if self.v_poliach is not None and self.potvrd_polia():
            self.platno.focus_set()

    def odstran(self):
        """Odstráni všetky vybrané úseky."""
        if self.vybrany is None:
            return
        self.zastav()
        vybrane, hlavny = self.vybrane(), self.useky[self.vybrany]
        self.useky[:] = [usek for i, usek in enumerate(self.useky) if i not in vybrane]
        self._zapis_krok(hlavny)
        self.vybrany, self.pribrane = None, []
        self.obnov_zoznam()
        self.kresli_useky()

    # ---- späť a znova ---------------------------------------------------------------

    def _zapis_krok(self, usek):
        """Hotovú zmenu úsekov zapíše ako jeden krok pre Späť; `usek` je ten, ktorého sa týkala.
        Volá sa až na konci zmeny. Keď sú úseky rovnaké ako predtým, krok nevznikne."""
        pred = self.zaznam
        self.zaznam = [(u, tuple(u)) for u in sorted(self.useky, key=poradie_useku)]
        if self.zaznam != pred:
            self.kroky_spat.append((pred, self.zaznam, usek))
            self.kroky_znova.clear()            # po novej zmene už niet čo opakovať

    def spat(self):
        """Ctrl+Z: rozpísanému poľu vráti pôvodnú hodnotu ako Escape, inak vráti poslednú zmenu úsekov."""
        if not self._vrat_pole():
            self._prejdi_krok(self.kroky_spat, self.kroky_znova, 0)

    def znova(self):
        """Ctrl+Y: zopakuje zmenu, ktorú vrátilo Ctrl+Z."""
        self._prejdi_krok(self.kroky_znova, self.kroky_spat, 1)

    def _prejdi_krok(self, odkial, kam, strana):
        """Úseky dá do stavu pred krokom (strana 0) alebo po ňom (1) a krok preloží na druhú stranu.
        Vrátené a zmenené úseky ostanú vybrané. Počas ťahania myšou a pod okienkom Spojiť nerobí nič."""
        if not odkial or self.tah is not None or self.spojenie is not None:
            return
        krok = odkial.pop()
        kam.append(krok)
        teraz, self.zaznam = krok[1 - strana], krok[strana]
        vybrany = None if self.vybrany is None else self.useky[self.vybrany]
        stare = {id(usek): hodnoty for usek, hodnoty in teraz}
        zmenene = [usek for usek, hodnoty in self.zaznam if stare.get(id(usek)) != hodnoty]
        for usek, hodnoty in self.zaznam:
            usek[:] = hodnoty
        self.useky[:] = [usek for usek, _ in self.zaznam]
        if len(self.useky) < len(teraz):
            self.zastav()                       # ako pri Odstrániť: zmiznutý úsek nemá hrať
        if zmenene:
            vybrany, self.pribrane = krok[2], zmenene
        elif not any(usek is vybrany for usek in self.useky):
            vybrany, self.pribrane = None, []   # vybraný úsek týmto krokom zmizol
        self.vybrany = None
        self._zorad(vybrany)

    # ---- myš na vlne ----------------------------------------------------------------

    def _najdi_hranu(self, x):
        """Vráti (úsek, 0 = začiatok | 1 = koniec), ak je myš pri okraji úseku."""
        najblizsia, vzdialenost = None, self.CHYT + 1
        for usek in self.useky:
            for koniec in (0, 1):
                d = abs(self.vzorka_na_x(usek[koniec]) - x)
                if d < vzdialenost:
                    najblizsia, vzdialenost = (usek, koniec), d
        return najblizsia

    def _usek_pod(self, x):
        """Poradie úseku pod myšou; z prekrývajúcich sa úsekov ten najkratší."""
        vzorka = self.x_na_vzorku(x)
        pod = [(u[1] - u[0], i) for i, u in enumerate(self.useky) if u[0] <= vzorka <= u[1]]
        return min(pod)[1] if pod else None

    def _vzorka_pod(self, x):
        return int(min(max(round(self.x_na_vzorku(x)), 0), len(self.zvuk)))

    def _mys_pohyb(self, udalost):
        if self.zvuk is not None and self.tah is None:
            self.platno.config(cursor='sb_h_double_arrow' if self._najdi_hranu(udalost.x) else '')

    def _mys_dole(self, udalost):
        self.platno.focus_set()
        if self.zvuk is None:
            return
        hrana = self._najdi_hranu(udalost.x)
        if hrana:
            usek, koniec = hrana
            self.tah = {'usek': usek, 'pevna': usek[1 - koniec]}
            self.vybrany, self.pribrane = next(i for i, u in enumerate(self.useky) if u is usek), []
            self.obnov_zoznam()
            self.kresli_useky()
        else:
            self.tah = {'usek': None, 'pevna': self._vzorka_pod(udalost.x), 'x': udalost.x}

    def _mys_tah(self, udalost):
        if self.tah is None:
            return
        tah = self.tah
        if tah['usek'] is None:
            if abs(udalost.x - tah['x']) < 4:
                return                          # malý pohyb je ešte klik
            tah['usek'] = [tah['pevna'], tah['pevna'], '']
            self.useky.append(tah['usek'])
        vzorka = self._vzorka_pod(udalost.x)
        usek = tah['usek']
        usek[0], usek[1] = min(tah['pevna'], vzorka), max(tah['pevna'], vzorka)
        self.vybrany, self.pribrane = next(i for i, u in enumerate(self.useky) if u is usek), []
        self.obnov_zoznam()
        self.kresli_useky()

    def _mys_hore(self, udalost):
        if self.tah is None:
            return
        usek, self.tah = self.tah['usek'], None
        if usek is None:
            # klik: vyber úsek pod myšou
            self.vybrany, self.pribrane = self._usek_pod(udalost.x), []
            self.obnov_zoznam()
            self.kresli_useky()
        elif usek[1] <= usek[0]:
            self.useky.remove(usek)             # úsek nulovej dĺžky nevznikne
            self.vybrany = None
            self._zorad()
        else:
            self._zorad(usek)
        if usek is not None:
            self._zapis_krok(usek)              # celé ťahanie je jeden krok

    def _koliesko(self, udalost):
        """Koliesko približuje a vzďaľuje; miesto pod kurzorom ostáva na mieste."""
        if self.zvuk is None:
            return
        vzoriek = len(self.zvuk)
        sirka = self._rozmery()[0]
        rozsah = (self.v_kon - self.v_zac) * (0.8 if udalost.delta > 0 else 1.25)
        rozsah = min(max(rozsah, min(vzoriek, 64)), vzoriek)
        zac = self.x_na_vzorku(udalost.x) - udalost.x / sirka * rozsah
        self.v_zac = min(max(zac, 0.0), vzoriek - rozsah)
        self.v_kon = self.v_zac + rozsah
        self.kresli()

    def _posun(self, *prikaz):
        """Posuvník pod vlnou."""
        if self.zvuk is None:
            return
        vzoriek = len(self.zvuk)
        rozsah = self.v_kon - self.v_zac
        if prikaz[0] == 'moveto':
            zac = float(prikaz[1]) * vzoriek
        else:
            zac = self.v_zac + int(prikaz[1]) * rozsah * (0.1 if prikaz[2] == 'units' else 0.9)
        self.v_zac = min(max(zac, 0.0), vzoriek - rozsah)
        self.v_kon = self.v_zac + rozsah
        self.kresli()

    # ---- prehrávanie ------------------------------------------------------------------

    def _hra_bezi(self):
        return self.hra is not None and (self.hra['slucka'] or
                                         time.perf_counter() - self.hra['start'] < self.hra['dlzka'])

    def prehraj_alebo_zastav(self):
        if self._hra_bezi():
            self.zastav()
        else:
            self.prehraj()

    def prehraj(self, slucka=False):
        """Vybraný úsek spracuje tou istou funkciou ako uloženie a prehrá ho."""
        if self.zvuk is None or not self.useky:
            self.obnov_stav(self.t['ziadny_usek'])
            return
        if self.vybrany is None:
            self.obnov_stav(self.t['vyber_usek'])
            return
        self.zastav()
        zac, kon, _ = self.useky[self.vybrany]
        self.poradie += 1
        subor = os.path.join(self.docasne, f'prehravanie_{self.poradie}.wav')
        try:
            zac, kon = vyrob_wav(self.zvuk, zac, kon, self.nastavenie(), subor)
            winsound.PlaySound(subor, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT |
                               (winsound.SND_LOOP if slucka else 0))
        except MemoryError:
            _zmaz(subor)
            self.oznam(self.t['malo_pamate'])
            return
        except (OSError, RuntimeError) as chyba:
            _zmaz(subor)
            self.oznam(self.t['chyba_prehratia'].format(chyba))
            return
        self.hra = {'zac': zac, 'dlzka': max((kon - zac) / VZORKOVANIE, 0.001), 'slucka': slucka,
                    'start': time.perf_counter(), 'subor': subor}
        self.obnov_stav()
        self._posun_rysku()

    def _posun_rysku(self):
        """Ryska beží po vlne podľa času od spustenia prehrávania."""
        self.po_ryske = None
        if self.hra is None:
            return
        ubehlo = time.perf_counter() - self.hra['start']
        self.platno.delete('ryska')
        if self.hra['slucka']:
            ubehlo %= self.hra['dlzka']
        elif ubehlo >= self.hra['dlzka'] + 0.5:
            self.zastav()                       # pol sekundy rezervy, aby zvuk dohral celý
            return
        if ubehlo < self.hra['dlzka']:
            x = self.vzorka_na_x(self.hra['zac'] + ubehlo * VZORKOVANIE)
            vrch = self._rozmery()[1] - self.VYSKA_OSI
            self.platno.create_line(x, 0, x, vrch, fill=FARBA_RYSKA, width=2, tags='ryska')
        self.po_ryske = self.koren.after(30, self._posun_rysku)

    def zastav(self):
        if self.hra is None:
            return
        winsound.PlaySound(None, 0)
        if self.po_ryske is not None:
            self.koren.after_cancel(self.po_ryske)
            self.po_ryske = None
        _zmaz(self.hra['subor'])
        self.hra = None
        self.platno.delete('ryska')

    # ---- uloženie ---------------------------------------------------------------------

    def uloz(self):
        """Všetky úseky naraz, vedľa pôvodného súboru."""
        if self.zvuk is None or not self.useky:
            self.oznam(self.t['ziadny_usek'])
            return
        try:
            cesty = uloz_useky(self.zvuk, self.useky, self.nastavenie(), self.zdroj)
        except MemoryError:
            self.oznam(self.t['malo_pamate'])
            return
        except OSError as chyba:
            self.oznam(self.t['chyba_ulozenia'].format(chyba))
            return
        self.oznac_ulozene()
        messagebox.showinfo(self.t['nazov'], self.t['ulozene'].format(len(cesty), os.path.dirname(self.zdroj)),
                            parent=self.koren)

    def oznac_ulozene(self):
        """Terajšie úseky sú uložené; čokoľvek iné je odteraz neuložená zmena."""
        self.ulozene_useky = [tuple(usek) for usek in self.useky]

    # ---- spojenie do jedného samplu ---------------------------------------------------

    def spoj_useky(self):
        """Do okienka Spojiť dá vybrané úseky, ak sú aspoň dva, inak všetky."""
        if self.vlakno is not None or self.spojenie is not None:
            return
        poradia = self.vybrane()
        if len(poradia) < 2:
            poradia = range(len(self.useky))
        if len(poradia) < 2:
            self.obnov_stav(self.t['malo_usekov'])
            return
        zdroje = []
        for i in poradia:
            zac, kon, nazov = self.useky[i]
            zdroje.append((nazov or str(i + 1), self.zvuk, zac, kon))
        self._otvor_spojenie(zdroje, self.zdroj, len(poradia) == len(self.useky))

    def spoj_subory(self):
        """Do okienka Spojiť dá hotové súbory. Otvorenej nahrávky a jej úsekov sa to nedotkne."""
        if self.vlakno is not None or self.spojenie is not None:
            return
        cesty = filedialog.askopenfilenames(parent=self.koren, title=self.t['subory_titulok'],
                                            filetypes=[(self.t['typy_media'], PRIPONY),
                                                       (self.t['typy_vsetko'], '*.*')])
        if not cesty:
            return                              # výber zrušený
        if len(cesty) < 2:
            self.obnov_stav(self.t['malo_suborov'])
            return
        self.poradie += 1
        casti = [(cesta, os.path.join(self.docasne, f'cast_{self.poradie}_{i}.pcm'))
                 for i, cesta in enumerate(zorad_podla_mena([os.path.normpath(c) for c in cesty]))]
        self.nacitava = casti[0][1]
        self.vlakno = threading.Thread(target=self._nacitaj_casti_v_pozadi, args=(casti,), daemon=True)
        self.vlakno.start()
        self._sleduj_nacitanie()

    def _spoj_nacitane(self, casti):
        """Súbory na spojenie sú načítané. Po spracovaní už ich dočasné súbory netreba."""
        zvuky = [otvor_zvuk(docasny) for _, docasny in casti]
        try:
            self._otvor_spojenie([(os.path.basename(cesta), zvuk, 0, len(zvuk))
                                  for (cesta, _), zvuk in zip(casti, zvuky)], casti[0][0], False)
        finally:
            for (_, docasny), zvuk in zip(casti, zvuky):
                zavri_zvuk(zvuk)
                _zmaz(docasny)

    def _otvor_spojenie(self, zdroje, prvy_zdroj, vsetky_useky):
        """Každú časť (názov, zvuk, začiatok, koniec) spracuje samostatne podľa volieb hlavného okna
        a s hotovými vzorkami otvorí okienko Spojiť."""
        self.zastav()
        nast = self.nastavenie()
        casti = []
        try:
            for nazov, zvuk, zac, kon in zdroje:
                vzorky, frekvencia, _, _ = spracuj_usek(zvuk, zac, kon, nast)
                casti.append((nazov, vzorky))
        except MemoryError:
            self.oznam(self.t['malo_pamate'])
            return
        self.spojenie = OknoSpojenia(self, casti, frekvencia, prvy_zdroj, vsetky_useky)

    # ---- koniec -------------------------------------------------------------------------

    def zavri(self):
        """Krížik a Koniec: zatvorí okno. Neuložené úseky zahodí iba so súhlasom."""
        if not self.zatvorene and self.potvrd_polia() and self._smie_zahodit():
            self.ukonci()

    def ukonci(self):
        """Zastaví zvuk aj FFmpeg, zmaže dočasné súbory a zatvorí okno. Na nič sa nepýta."""
        self.zatvorene = True
        if self.spojenie is not None:
            self.spojenie.zavri()
        self.zastav()
        self.stop.set()
        if self.po_nacitani is not None:
            self.koren.after_cancel(self.po_nacitani)
        while self.vlakno is not None and self.vlakno.is_alive():
            for proces in list(self.procesy):
                if proces.poll() is None:
                    proces.kill()
            self.vlakno.join(0.1)
        while not self.fronta.empty():
            sprava = self.fronta.get_nowait()
            if sprava[0] == 'hotovo':
                zavri_zvuk(sprava[3])           # súbor načítaný tesne pred zatvorením
        self._uvolni_zvuk()
        self._zrus_docasne()
        self.koren.destroy()

    def _zrus_docasne(self):
        """Zmaže dočasnú zložku okna aj so zámkom. Druhé volanie už nerobí nič."""
        if self.zamok is not None:
            zrus_docasnu_zlozku(self.docasne, self.zamok)
            self.zamok = None


# ============================================================================
#  OKIENKO SPOJIŤ
# ============================================================================

class OknoSpojenia:
    """Jedno okienko pre vybrané úseky aj pre hotové súbory. Dostane už spracované časti, mení iba
    ich poradie a pauzu. Kým je otvorené, hlavné okno neprijíma myš ani klávesy."""

    def __init__(self, hlavne, casti, frekvencia, prvy_zdroj, vsetky_useky):
        self.hlavne, self.t = hlavne, hlavne.t
        self.casti = casti                      # (názov, vzorky) v poradí spojenia
        self.frekvencia = frekvencia
        self.zlozka, meno = os.path.split(prvy_zdroj)
        self.nazov = os.path.splitext(meno)[0] + PRIPONA_SPOJENIA
        self.vsetky_useky = vsetky_useky        # áno = po uložení sa úseky berú ako uložené
        self.subor = None                       # dočasný súbor, ktorý sa vypočúva
        self._postav()
        self._obnov_zoznam(0)
        self._zmena()

    def _postav(self):
        t, koren = self.t, self.hlavne.koren
        o = self.okno = tk.Toplevel(koren)
        o.withdraw()                            # ukáže sa až hotové a na svojom mieste
        o.title(t['spojit_titulok'])
        o.transient(koren)
        o.resizable(False, False)
        o.protocol('WM_DELETE_WINDOW', self.zavri)

        vrch = ttk.Frame(o, padding=(12, 12, 12, 6))
        vrch.pack(fill='x')
        self.zoznam = ttk.Treeview(vrch, columns=('n', 'd'), show='headings', height=8, selectmode='browse')
        for stlpec, text, sirka, kde in (('n', t['s_nazov'], 300, 'w'), ('d', t['s_dlzka'], 100, 'center')):
            self.zoznam.heading(stlpec, text=text)
            self.zoznam.column(stlpec, width=sirka, anchor=kde)
        self.zoznam.pack(side='left')
        zvisly = ttk.Scrollbar(vrch, orient='vertical', command=self.zoznam.yview)
        zvisly.pack(side='left', fill='y')
        self.zoznam.configure(yscrollcommand=zvisly.set)
        poradie = ttk.Frame(vrch, padding=(10, 0, 0, 0))
        poradie.pack(side='left', fill='y')
        ttk.Button(poradie, text=t['b_vyssie'], command=lambda: self._posun(-1)).pack(fill='x')
        ttk.Button(poradie, text=t['b_nizsie'], command=lambda: self._posun(1)).pack(fill='x', pady=(6, 0))

        self.p_s_pauzou = tk.BooleanVar(o, value=True)
        self.p_pauza = tk.StringVar(o, value=str(PAUZA_S).replace('.', ','))
        self.p_dlzka, self.p_nazov = tk.StringVar(o), tk.StringVar(o, value=self.nazov)
        riadok = ttk.Frame(o, padding=(12, 6))
        riadok.pack(fill='x')
        ttk.Checkbutton(riadok, text=t['pauza'], variable=self.p_s_pauzou).pack(side='left')
        self.pole_pauzy = ttk.Entry(riadok, textvariable=self.p_pauza, width=6)
        self.pole_pauzy.pack(side='left', padx=(8, 4))
        ttk.Label(riadok, text=t['sekund']).pack(side='left')
        ttk.Label(riadok, textvariable=self.p_dlzka).pack(side='right')
        for premenna in (self.p_s_pauzou, self.p_pauza):
            premenna.trace_add('write', self._zmena)

        riadok = ttk.Frame(o, padding=(12, 6))
        riadok.pack(fill='x')
        ttk.Label(riadok, text=t['s_nazov']).pack(side='left', padx=(0, 8))
        ttk.Entry(riadok, textvariable=self.p_nazov).pack(side='left', fill='x', expand=True)

        riadok = ttk.Frame(o, padding=(12, 8, 12, 12))
        riadok.pack(fill='x')
        for kluc, prikaz in (('b_vypocut', self.vypocuj), ('m_zastavit', self.zastav)):
            ttk.Button(riadok, text=t[kluc], **self.hlavne.ikona(kluc), command=prikaz).pack(side='left', padx=(0, 6))
        for kluc, prikaz in (('b_zrusit', self.zavri), ('b_ulozit', self.uloz)):
            ttk.Button(riadok, text=t[kluc], command=prikaz).pack(side='right', padx=(6, 0))

        o.tk.call('tk::PlaceWindow', o, 'widget', koren)
        koren.attributes('-disabled', True)
        self.zoznam.focus_set()

    def _oznam(self, text):
        messagebox.showwarning(self.t['nazov'], text, parent=self.okno)

    def _obnov_zoznam(self, vybrany):
        self.zoznam.delete(*self.zoznam.get_children())
        for poradie, (nazov, vzorky) in enumerate(self.casti):
            self.zoznam.insert('', 'end', iid=str(poradie), values=(nazov, pis_cas(len(vzorky) / self.frekvencia)))
        self.zoznam.selection_set(str(vybrany))
        self.zoznam.focus(str(vybrany))
        self.zoznam.see(str(vybrany))

    def _posun(self, krok):
        """Vybranú časť posunie v poradí o jedno miesto."""
        stare = int(self.zoznam.selection()[0])
        nove = stare + krok
        if 0 <= nove < len(self.casti):
            self.casti[stare], self.casti[nove] = self.casti[nove], self.casti[stare]
            self._obnov_zoznam(nove)
            self._zmena()

    def _kusy(self):
        """Výsledok po kusoch v terajšom poradí a s terajšou pauzou. Nepovolená pauza = None."""
        pauza = citaj_pauzu(self.p_pauza.get()) if self.p_s_pauzou.get() else 0
        if pauza is None:
            return None
        return poskladaj([vzorky for _, vzorky in self.casti], self.frekvencia, pauza)

    def _zmena(self, *_):
        """Zmenilo sa poradie alebo pauza: staré vypočutie už neplatí a dĺžka výsledku je iná."""
        self.zastav()
        self.pole_pauzy.state(['!disabled' if self.p_s_pauzou.get() else 'disabled'])
        kusy = self._kusy()
        dlzka = '–' if kusy is None else pis_cas(sum(len(kus) for kus in kusy) / self.frekvencia)
        self.p_dlzka.set(self.t['dlzka_vysledku'].format(dlzka))

    def vypocuj(self):
        """Prehrá presne to, čo by sa uložilo."""
        self.zastav()
        kusy = self._kusy()
        if kusy is None:
            self._oznam(self.t['zla_pauza'])
            return
        self.hlavne.poradie += 1
        self.subor = os.path.join(self.hlavne.docasne, f'spojenie_{self.hlavne.poradie}.wav')
        try:
            zapis_wav(self.subor, self.frekvencia, kusy)
            winsound.PlaySound(self.subor, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_NODEFAULT)
        except MemoryError:
            self.zastav()
            self._oznam(self.t['malo_pamate'])
        except (OSError, RuntimeError) as chyba:
            self.zastav()
            self._oznam(self.t['chyba_vypocutia'].format(chyba))

    def zastav(self):
        if self.subor is not None:
            winsound.PlaySound(None, 0)
            _zmaz(self.subor)
            self.subor = None

    def uloz(self):
        """Uloží spojenie vedľa prvého zdroja a zatvorí okienko. Prázdny názov = predvolený."""
        nazov = uprav_nazov(self.p_nazov.get())
        if nazov is None:
            self._oznam(self.t['zly_nazov'].format(self.p_nazov.get().strip()))
            return
        kusy = self._kusy()
        if kusy is None:
            self._oznam(self.t['zla_pauza'])
            return
        try:
            cesta = zapis_novy(mena_suborov(self.zlozka, nazov or self.nazov),
                               lambda subor: zapis_wav(subor, self.frekvencia, kusy))
        except MemoryError:
            self._oznam(self.t['malo_pamate'])
            return
        except OSError as chyba:
            self._oznam(self.t['chyba_spojenia'].format(chyba))
            return
        self.zavri()
        if self.vsetky_useky:
            self.hlavne.oznac_ulozene()
        messagebox.showinfo(self.t['nazov'], self.t['ulozene_spojenie'].format(os.path.basename(cesta), self.zlozka),
                            parent=self.hlavne.koren)

    def zavri(self):
        """Zastaví vypočutie, zmaže jeho dočasný súbor a vráti sa do hlavného okna."""
        self.zastav()
        self.hlavne.koren.attributes('-disabled', False)    # ešte pred zatvorením, inak fokus dostane iný program
        self.okno.destroy()
        self.hlavne.spojenie = None
        self.hlavne.platno.focus_set()


# ============================================================================
#  ŠTART
# ============================================================================

def vyber_jazyk():
    """Malé okno s otázkou na jazyk. Zatvorenie okna = koniec programu."""
    okno = tk.Tk()
    okno.title(TEXTY['sk']['nazov'])
    okno.resizable(False, False)
    volba = []

    def zvol(kod):
        volba.append(kod)
        okno.destroy()

    ttk.Label(okno, text=OTAZKA_JAZYK, padding=(40, 16, 40, 8)).pack()
    tlacidla = ttk.Frame(okno, padding=(20, 4, 20, 18))
    tlacidla.pack()
    predvolene = None
    for kod, meno in JAZYKY.items():
        tlacidlo = ttk.Button(tlacidla, text=meno, command=lambda k=kod: zvol(k))
        tlacidlo.pack(side='left', padx=6)
        if kod == 'sk':
            predvolene = tlacidlo

    def potvrd(_udalost):
        """Enter potvrdí tlačidlo, na ktorom je fokus."""
        kde = okno.focus_get()
        (kde if isinstance(kde, ttk.Button) else predvolene).invoke()

    okno.bind('<Return>', potvrd)
    okno.eval('tk::PlaceWindow . center')
    okno.update_idletasks()         # fokus dostane až tlačidlo, ktoré je už na obrazovke
    predvolene.focus_set()
    okno.mainloop()
    return volba[0] if volba else None


def main():
    over_texty()
    citac = argparse.ArgumentParser(description='AUDIO SAMPLER · ADVANCED')
    citac.add_argument('--jazyk', choices=(*JAZYKY, 'cz'))
    volby = citac.parse_args()
    uprac_docasne()

    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)      # ostré písmo na obrazovke s mierkou
    except (AttributeError, OSError):
        pass

    jazyk = volby.jazyk or vyber_jazyk()
    if jazyk is None:
        return
    if jazyk == 'cz':
        jazyk = 'cs'

    if not shutil.which('ffmpeg') or not shutil.which('ffprobe'):
        sprava = TEXTY[jazyk]['chyba_ffmpeg'].format(PRIKAZ_FFMPEG)
        print(sprava)
        okno = tk.Tk()
        okno.withdraw()
        messagebox.showerror(TEXTY[jazyk]['nazov'], sprava, parent=okno)
        okno.destroy()
        sys.exit(1)

    koren = tk.Tk()
    okno = Okno(koren, jazyk)
    try:
        koren.mainloop()
    except KeyboardInterrupt:           # Ctrl+C v termináli
        okno.ukonci()


if __name__ == '__main__':
    main()
