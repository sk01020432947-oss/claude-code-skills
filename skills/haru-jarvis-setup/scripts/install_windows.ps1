# 나만의 자비스 윈도우 설치. 실행: powershell -ExecutionPolicy Bypass -File install_windows.ps1
$ErrorActionPreference = "Stop"
$Dest = if ($env:JARVIS_HOME) { $env:JARVIS_HOME } else { "$env:USERPROFILE\jarvis-lab" }
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path

# 파이썬 3.12 (openwakeword가 최신 3.13+에서 안 깔릴 수 있어 3.12로 고정)
$py = $null
try { & py -3.12 -c "print(1)" *> $null; if ($LASTEXITCODE -eq 0) { $py = @("py", "-3.12") } } catch {}
if (-not $py) {
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    $py = @("py", "-3.12")
}
New-Item -ItemType Directory -Force -Path $Dest | Out-Null
Copy-Item "$Here\jarvis.py" "$Dest\jarvis.py" -Force
if (-not (Test-Path "$Dest\.venv")) { & $py[0] $py[1] -m venv "$Dest\.venv" }
& "$Dest\.venv\Scripts\python.exe" -m pip install -q --upgrade pip
& "$Dest\.venv\Scripts\python.exe" -m pip install -q sounddevice numpy groq openwakeword

if (-not (Get-Command claude -ErrorAction SilentlyContinue)) {
    Write-Host "※ Claude Code가 없습니다. 이 명령으로 설치한 뒤 새 창에서 claude 를 실행해 로그인하세요:"
    Write-Host "   irm https://claude.ai/install.ps1 | iex"
}
Add-Type -AssemblyName System.Speech; $s = New-Object System.Speech.Synthesis.SpeechSynthesizer
if (-not ($s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq "ko-KR" })) {
    Write-Host "※ 한국어 음성이 없습니다: 설정 > 시간 및 언어 > 언어 > 한국어 > 음성 팩 추가"
}
& "$Dest\.venv\Scripts\python.exe" "$Dest\jarvis.py" --selftest
Write-Host "설치 위치: $Dest"
Write-Host "Groq 무료 키를 넣는 법(한 번만): setx GROQ_API_KEY 키값   (새 창부터 적용)"
Write-Host "실행: $Dest\.venv\Scripts\python.exe $Dest\jarvis.py   (호출어: --wake, 글로 시험: --text)"
