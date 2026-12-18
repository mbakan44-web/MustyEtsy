# MustyEtsy - Bilgisayar acilisinda buluttaki yeni Word raporlarini otomatik indirme betigi
$ErrorActionPreference = "SilentlyContinue"
$RepoDir = "D:\ETSY"
$LogFile = Join-Path $RepoDir "sync.log"

function Write-SyncLog([string]$Msg) {
    $ts = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    Add-Content -Path $LogFile -Value "[$ts] $Msg" -Encoding UTF8
}

Set-Location $RepoDir

# Acilista Wi-Fi / internet baglantisinin hazir olmasini bekle (en fazla 90 saniye)
$connected = $false
for ($i = 0; $i -lt 18; $i++) {
    if (Test-Connection -ComputerName "github.com" -Count 1 -Quiet) {
        $connected = $true
        break
    }
    Start-Sleep -Seconds 5
}

if (-not $connected) {
    Write-SyncLog "Internet baglantisi bulunamadi, senkronizasyon atlandi."
    exit 0
}

$output = & git -C $RepoDir pull --rebase --autostash -X theirs origin main 2>&1
Write-SyncLog ("GitHub senkronizasyonu tamamlandi: " + ($output -join " | "))
