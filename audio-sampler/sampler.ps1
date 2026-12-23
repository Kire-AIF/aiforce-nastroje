<#
    AUDIO SAMPLER  ·  BASIC
    ------------------------------------------------------
    USEFUL nástroj (AIForce). Z videa alebo zvukového súboru
    vyreže úsek podľa času a uloží ho ako WAV vedľa originálu.
    Originál iba číta. Nič neposiela, nič nesťahuje.
    Nepotrebuje admin práva.

    Potrebuje FFmpeg. Inštaluje sa raz, jedným príkazom:
        winget install -e --id Gyan.FFmpeg
    Potom treba otvoriť nové okno PowerShellu.

    Spustenie:
        powershell -ExecutionPolicy Bypass -File .\sampler.ps1
        powershell -ExecutionPolicy Bypass -File .\sampler.ps1 -Hudba
        powershell -ExecutionPolicy Bypass -File .\sampler.ps1 -Jazyk sk -Subor "D:\video.mp4" -Od 1:30 -Do 2:45

    -Hudba = voliteľné. WAV 44 100 Hz stereo.
             Bez prepínača 22 050 Hz mono (hlas pre AI).
    -Jazyk = voliteľné. sk alebo cs (cz sa berie ako cs).
    -Subor, -Od, -Do = voliteľné. So súborom v prepínači sa skript
             na nič nepýta: chýbajúce -Od je začiatok, chýbajúce -Do koniec.

    Cieľ: PowerShell 5.1 (súčasť Windows 11).
    Verzia: 1
#>

param(
    [string]$Subor,
    [string]$Od,
    [string]$Do,
    [switch]$Hudba,
    [ValidateSet('sk', 'cs', 'cz')][string]$Jazyk
)

# ============================================================================
#  TEXTY  –  všetko, čo používateľ vidí, v dvoch jazykoch, bez diakritiky
#  (konzola 5.1 ju nemusí zobraziť správne)
# ============================================================================
$PytJazyk = 'Jazyk (1 = Slovensky, 2 = Cesky, Enter = 1)'      # ešte sa nevie, ktorý jazyk platí
$TL = @{
  sk = @{
    Uvod       = 'AUDIO SAMPLER - vyreze zvuk z videa alebo zvukoveho suboru. Original iba cita.'
    ChybaFF    = 'Chyba FFmpeg. Nainstaluj ho tymto prikazom a potom otvor nove okno PowerShellu:'
    PytSubor   = 'Subor (presun ho mysou do okna, Enter = koniec)'
    NieJeSub   = 'Taky subor neexistuje: {0}'
    NieJeZvuk  = 'V tomto subore sa nenasla zvukova stopa.'
    Poskodeny  = 'Subor sa neda precitat. Je poskodeny alebo to nie je video ani zvuk.'
    Dlzka      = 'Dlzka: {0}'
    PytOd      = 'Zaciatok, napr. 1:30 (Enter = od zaciatku)'
    PytDo      = 'Koniec, napr. 2:45 (Enter = do konca)'
    ZlyCas     = 'Casu nerozumiem: {0}. Pis sekundy (90), min:sek (1:30) alebo hod:min:sek (0:01:30.5).'
    ZleGranice = 'Koniec musi byt neskor ako zaciatok a zaciatok pred koncom suboru.'
    Pracujem   = 'Rezem...'
    Hotovo     = 'Hotovo: {0} (dlzka {1})'
    Zlyhalo    = 'FFmpeg vyrez nevyrobil. Dovod je vypisany vyssie.'
    PytDalsi   = 'Dalsi vyrez z toho isteho suboru? (a = ano, Enter = koniec)'
    Ano        = @('a', 'ano', 'áno')
  }
  cs = @{
    Uvod       = 'AUDIO SAMPLER - vyrizne zvuk z videa nebo zvukoveho souboru. Original jen cte.'
    ChybaFF    = 'Chybi FFmpeg. Nainstaluj ho timto prikazem a potom otevri nove okno PowerShellu:'
    PytSubor   = 'Soubor (pretahni ho mysi do okna, Enter = konec)'
    NieJeSub   = 'Takovy soubor neexistuje: {0}'
    NieJeZvuk  = 'V tomto souboru se nenasla zvukova stopa.'
    Poskodeny  = 'Soubor nelze precist. Je poskozeny, nebo to neni video ani zvuk.'
    Dlzka      = 'Delka: {0}'
    PytOd      = 'Zacatek, napr. 1:30 (Enter = od zacatku)'
    PytDo      = 'Konec, napr. 2:45 (Enter = do konce)'
    ZlyCas     = 'Casu nerozumim: {0}. Pis sekundy (90), min:sek (1:30) nebo hod:min:sek (0:01:30.5).'
    ZleGranice = 'Konec musi byt pozdeji nez zacatek a zacatek pred koncem souboru.'
    Pracujem   = 'Striham...'
    Hotovo     = 'Hotovo: {0} (delka {1})'
    Zlyhalo    = 'FFmpeg vyrez nevyrobil. Duvod je vypsany vyse.'
    PytDalsi   = 'Dalsi vyrez ze stejneho souboru? (a = ano, Enter = konec)'
    Ano        = @('a', 'ano', 'áno')
  }
}

$Bodka = [Globalization.CultureInfo]::InvariantCulture

# ============================================================================
#  FUNKCIE
# ============================================================================

# Text s časom prevedie na sekundy. Nezrozumiteľný čas vráti ako -1.
function Read-Cas([string]$Text) {
    $t = $Text.Trim().Replace(',', '.')
    if ($t -notmatch '^(\d+:){0,2}\d+(\.\d+)?$') { return [double]-1 }
    $sek = [double]0
    foreach ($cast in $t.Split(':')) { $sek = $sek * 60 + [double]::Parse($cast, $Bodka) }
    return $sek
}

# Sekundy zapíše ako h:mm:ss.d (celé hodiny, nič sa nezaokrúhľuje nahor).
function Format-Cas([double]$Sek) {
    $d = [math]::Floor($Sek * 10 + 0.001)
    return ('{0}:{1:00}:{2:00}.{3}' -f [math]::Floor($d / 36000), ([math]::Floor($d / 600) % 60), ([math]::Floor($d / 10) % 60), ($d % 10))
}

# Dĺžka súboru v sekundách. Keď ju súbor neuvádza, vráti 0.
function Get-Dlzka([string]$Cesta) {
    $v = [string](& ffprobe -v error -show_entries format=duration -of csv=p=0 -i $Cesta)
    $n = [double]0
    [void][double]::TryParse($v.Trim(), [Globalization.NumberStyles]::Float, $Bodka, [ref]$n)
    return $n
}

# Prvé voľné meno vedľa originálu. Existujúci súbor sa nikdy neprepíše.
function Get-VolneMeno([string]$Cesta) {
    $zaklad = Join-Path ([IO.Path]::GetDirectoryName($Cesta)) ([IO.Path]::GetFileNameWithoutExtension($Cesta))
    $i = 1
    while (Test-Path -LiteralPath ('{0}_sample_{1:00}.wav' -f $zaklad, $i)) { $i++ }
    return ('{0}_sample_{1:00}.wav' -f $zaklad, $i)
}

# Overí časy a vyreže jeden úsek. Vráti $true, keď WAV vznikol.
function New-Vyrez([string]$Cesta, [double]$Dlzka, [string]$TextOd, [string]$TextDo) {
    $zac = [double]0
    $kon = [double]0          # 0 = do konca súboru
    if ($TextOd.Trim()) { $zac = Read-Cas $TextOd; if ($zac -lt 0) { Write-Host ($T.ZlyCas -f $TextOd) -ForegroundColor Yellow; return $false } }
    if ($TextDo.Trim()) { $kon = Read-Cas $TextDo; if ($kon -lt 0) { Write-Host ($T.ZlyCas -f $TextDo) -ForegroundColor Yellow; return $false } }
    if (($TextDo.Trim() -and $kon -le $zac) -or ($Dlzka -gt 0 -and $zac -ge $Dlzka)) {
        Write-Host $T.ZleGranice -ForegroundColor Yellow
        return $false
    }

    $ciel = Get-VolneMeno $Cesta
    $hz = '22050'; $kanaly = '1'
    if ($Hudba) { $hz = '44100'; $kanaly = '2' }

    # -ss za -i: FFmpeg číta od začiatku, rez je presný aj pri starých videách.
    $prikaz = @('-v', 'error', '-nostdin', '-n', '-i', $Cesta, '-ss', $zac.ToString('0.###', $Bodka))
    if ($kon -gt 0) { $prikaz += @('-t', ($kon - $zac).ToString('0.###', $Bodka)) }
    $prikaz += @('-map', '0:a:0')
    # Samotné „-ac 2“ by mono nahrávku stíšilo o 3 dB, preto sa jej kanál skopíruje do oboch strán.
    if ($Hudba -and $Mono) { $prikaz += @('-af', 'pan=stereo|FL=FL+FC|FR=FR+FC') }
    $prikaz += @('-acodec', 'pcm_s16le', '-ar', $hz, '-ac', $kanaly, $ciel)

    Write-Host $T.Pracujem
    & ffmpeg @prikaz | Out-Host
    if ($LASTEXITCODE -ne 0 -or -not (Test-Path -LiteralPath $ciel)) {
        Write-Host $T.Zlyhalo -ForegroundColor Red
        return $false
    }
    Write-Host ($T.Hotovo -f $ciel, (Format-Cas (Get-Dlzka $ciel))) -ForegroundColor Green
    return $true
}

# ============================================================================
#  BEH
# ============================================================================

# Jazyk: z prepínača, so súborom v prepínači slovenčina, inak otázka.
if (-not $Jazyk) {
    $Jazyk = 'sk'
    if (-not $Subor) {
        do { $o = ([string](Read-Host $PytJazyk)).Trim() } until ($o -in @('', '1', '2'))
        if ($o -eq '2') { $Jazyk = 'cs' }
    }
}
if ($Jazyk -eq 'cz') { $Jazyk = 'cs' }
$T = $TL[$Jazyk]

Write-Host ''
Write-Host $T.Uvod -ForegroundColor Cyan

if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue) -or -not (Get-Command ffprobe -ErrorAction SilentlyContinue)) {
    Write-Host $T.ChybaFF -ForegroundColor Yellow
    Write-Host '    winget install -e --id Gyan.FFmpeg'
    exit 1
}

$pytat = -not $Subor
while ($true) {
    if ($pytat) { $Subor = [string](Read-Host $T.PytSubor) }
    # Súbor presunutý myšou príde v úvodzovkách.
    $cesta = $Subor.Trim().Trim('"', "'")
    if (-not $cesta) { exit 0 }

    $problem = ''
    if (-not (Test-Path -LiteralPath $cesta -PathType Leaf)) { $problem = $T.NieJeSub -f $cesta }
    else {
        $cesta = (Get-Item -LiteralPath $cesta).FullName
        # Hlásenia ffprobe sa tu nevypisujú: poškodený súbor prezradí návratový kód.
        $stopa = & ffprobe -v error -select_streams a:0 -show_entries stream=channels -of csv=p=0 -i $cesta 2>$null
        if ($LASTEXITCODE -ne 0) { $problem = $T.Poskodeny }
        elseif (-not $stopa) { $problem = $T.NieJeZvuk }
        $Mono = @($stopa)[0] -eq '1'
    }
    if (-not $problem) { break }
    Write-Host $problem -ForegroundColor Yellow
    if (-not $pytat) { exit 1 }
}

$dlzka = Get-Dlzka $cesta
if ($dlzka -gt 0) { Write-Host ($T.Dlzka -f (Format-Cas $dlzka)) }

if (-not $pytat) {
    if (New-Vyrez $cesta $dlzka $Od $Do) { exit 0 }
    exit 1
}

do {
    $hotovo = New-Vyrez $cesta $dlzka ([string](Read-Host $T.PytOd)) ([string](Read-Host $T.PytDo))
    # Po chybe v čase sa pýta znova, po hotovom výreze ponúkne ďalší.
    $dalej = $true
    if ($hotovo) { $dalej = ([string](Read-Host $T.PytDalsi)).Trim() -in $T.Ano }
} while ($dalej)
