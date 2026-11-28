# Lance toute la démo de la carte AFI+ (Windows, PowerShell) :
#   plateforme de données 8800 (Docker) · Afifa 8810 (gca-agents) · voix locale 8830 · site 4202
# Usage, depuis le dossier du site (afi-data-platform/ dans le dépôt de l'équipe) :
#   powershell -ExecutionPolicy Bypass -File scripts\demarrer.ps1
# Chaque service s'ouvre dans sa propre fenêtre ; fermez-la pour l'arrêter.
$ErrorActionPreference = 'Stop'
$site = Split-Path -Parent $PSScriptRoot
$agents = Join-Path (Split-Path -Parent $site) 'gca-agents'
if ($env:GCA_AGENTS_DIR) { $agents = $env:GCA_AGENTS_DIR }

function Test-Port($port) { (Test-NetConnection 127.0.0.1 -Port $port -WarningAction SilentlyContinue).TcpTestSucceeded }
function Start-Window($titre, $dossier, $commande) {
  Start-Process powershell -WorkingDirectory $dossier -ArgumentList '-NoExit', '-Command', "`$host.UI.RawUI.WindowTitle='$titre'; $commande"
}

Write-Host '1/5 Plateforme de données (Docker, port 8800)…'
if (Test-Port 8800) { Write-Host '   déjà lancée' } else {
  Push-Location $site; docker compose up -d db scheduler; Pop-Location
}

Write-Host '2/5 Afifa (gca-agents, port 8810)…'
if (Test-Port 8810) { Write-Host '   déjà lancée' }
elseif (Test-Path (Join-Path $agents '.venv\Scripts\python.exe')) {
  if (-not (Test-Path (Join-Path $agents 'var\ontologie\afi.ttl'))) {
    Write-Host '   première fois : génération du graphe de connaissances (≈ 40 s)…'
    & (Join-Path $agents '.venv\Scripts\python.exe') -m afifa.ontologie generer
  }
  Start-Window 'Afifa 8810' $agents '.venv\Scripts\python -m afifa.api'
} else { Write-Warning "gca-agents introuvable ou non installé ($agents) : voir gca-agents\INSTALL.md. Afifa gardera ses réponses par défaut." }

Write-Host '3/5 Voix locale (port 8830)…'
$voix = Join-Path $site 'voix'
if (Test-Port 8830) { Write-Host '   déjà lancée' }
elseif (Test-Path (Join-Path $voix '.venv\Scripts\python.exe')) {
  if (-not (Test-Path (Join-Path $voix 'models\voice\faster-whisper-small\model.bin'))) {
    Write-Warning 'Modèles vocaux absents : lancez voix\.venv\Scripts\python voix\telecharger_modeles.py (≈ 560 Mo) ou copiez-les dans voix\models\voice.'
  }
  Start-Window 'Voix 8830' $voix '.venv\Scripts\python app.py'
} else { Write-Warning 'Voix non installée : voir voix\README.md. Le site reste utilisable (lecture par les voix du système).' }

Write-Host '4/5 Portail : comptes et demandes (port 8840)…'
$portail = Join-Path $site 'portail'
if (Test-Port 8840) { Write-Host '   déjà lancé' }
elseif (Test-Path (Join-Path $portail '.env')) { Start-Window 'Portail 8840' $portail '.venv\Scripts\python app.py' }
else { Write-Warning 'Portail non installé : voir portail\README.md (comptes et demandes d’acquisition indisponibles).' }

Write-Host '5/5 Site (port 4202)…'
if (-not (Test-Path (Join-Path $site 'node_modules'))) { Push-Location $site; npm ci; Pop-Location }
Start-Window 'Site 4202' $site 'npm start -- --port 4202'

Write-Host "`nVérifications dans 20 s…"
Start-Sleep -Seconds 20
foreach ($u in 'http://127.0.0.1:8800/tools', 'http://127.0.0.1:8810/sante', 'http://127.0.0.1:8830/api/voice/status?langue=fr', 'http://127.0.0.1:8840/api/portail/sante') {
  try { $r = Invoke-WebRequest $u -UseBasicParsing -TimeoutSec 5; Write-Host "  OK   $u" } catch { Write-Host "  ---  $u (pas encore prêt ou non installé)" }
}
Write-Host "`nOuvrez http://localhost:4202"
