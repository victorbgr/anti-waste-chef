$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
# Python 3.11+ must already be installed. No system configuration changes.
if (!(Test-Path -LiteralPath '.venv/Scripts/python.exe')) { py -3 -m venv .venv }
& '.venv/Scripts/python.exe' -m pip install -r requirements.txt
New-Item -ItemType Directory -Force -Path 'runtime','models' | Out-Null
$release = Invoke-RestMethod 'https://api.github.com/repos/ggml-org/llama.cpp/releases/tags/b13269'
$asset = $release.assets | Where-Object name -EQ 'llama-b13269-bin-win-cpu-x64.zip' | Select-Object -First 1
if (!$asset) { throw 'Official CPU binary not found.' }
Invoke-WebRequest -Uri $asset.browser_download_url -OutFile 'runtime/llama.zip'
if ($asset.digest -and $asset.digest.StartsWith('sha256:')) {
    $actual = (Get-FileHash -LiteralPath 'runtime/llama.zip' -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $asset.digest.Substring(7)) { throw 'llama.cpp checksum mismatch.' }
}
Expand-Archive -LiteralPath 'runtime/llama.zip' -DestinationPath 'runtime/llama' -Force
Invoke-WebRequest -Uri 'https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF/resolve/main/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf' -OutFile 'models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf'
$modelManifest = Get-Content -LiteralPath 'docs/release_assets.json' -Raw | ConvertFrom-Json
$expectedModel = $modelManifest.assets | Where-Object name -EQ 'Qwen2.5-1.5B-Instruct-Q4_K_M.gguf'
$downloadedModelHash = (Get-FileHash -LiteralPath 'models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf' -Algorithm SHA256).Hash.ToLower()
if ($downloadedModelHash -ne $expectedModel.sha256) { throw 'Model checksum differs from the measured release.' }
& '.venv/Scripts/python.exe' scripts/warmup.py
Write-Host 'Ready. Run ./start_model.ps1 in a terminal, then ./run_app.ps1 in another.'
