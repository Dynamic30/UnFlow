$lock = "$env:TEMP\unflow.lock"
$stop = "$env:TEMP\unflow.stop"

$python = "$PSScriptRoot\.venv\Scripts\pythonw.exe"
$envFile = "$PSScriptRoot\.env"
if (Test-Path $envFile) {
    $line = Get-Content $envFile | Where-Object { $_ -match '^\s*PYTHON_BIN=' } | Select-Object -First 1
    if ($line) { $python = ($line -split '=', 2)[1].Trim().Trim('"', "'") }
}

if ((Test-Path $lock) -and (Get-Process -Id (Get-Content $lock) -ErrorAction SilentlyContinue)) {
    New-Item -ItemType File -Path $stop -Force | Out-Null
} else {
    $proc = Start-Process -FilePath $python -ArgumentList "main.py" -WorkingDirectory $PSScriptRoot -PassThru
    Set-Content -Path $lock -Value $proc.Id
}
