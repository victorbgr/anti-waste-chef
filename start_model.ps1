$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot
$serverPath = Join-Path $PSScriptRoot 'runtime/llama/llama-server.exe'
$modelPath = Join-Path $PSScriptRoot 'models/Qwen2.5-1.5B-Instruct-Q4_K_M.gguf'
if (!(Test-Path -LiteralPath $serverPath) -or !(Test-Path -LiteralPath $modelPath)) {
    throw 'Run setup_local.ps1 first, or configure an API endpoint in .env.'
}
& $serverPath -m $modelPath --host 127.0.0.1 --port 8081 -c 8192 -t 6 --alias anti-waste-local --jinja
