# Windows PowerShell 5.1 / PowerShell 7. No administrator role required.
& {
    $ErrorActionPreference = 'Stop'
    $ProgressPreference = 'SilentlyContinue'
    if ($env:OS -ne 'Windows_NT') { throw 'Use instalar.sh no macOS ou Linux.' }
    function Find-ArenaPython {
        $candidates = @('python.exe','python3.exe','py.exe',"$env:LOCALAPPDATA\Programs\Python\Python313\python.exe")
        foreach ($name in $candidates) {
            $cmd = Get-Command $name -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
            if (!$cmd -or $cmd.Source -match '\\Microsoft\\WindowsApps\\python3?\.exe$') { continue }
            $exe = & $cmd.Source -c "import sys, sqlite3; assert sys.version_info >= (3,9); print(sys.executable)" 2>$null
            if ($LASTEXITCODE -eq 0 -and $exe -and (Test-Path -LiteralPath $exe)) { return $exe }
        }
    }
    $python = Find-ArenaPython
    if (!$python) {
        if (!(Get-Command winget.exe -ErrorAction SilentlyContinue)) {
            throw 'Instale Python 3.9+ em https://www.python.org/downloads/windows/ e repita o comando.'
        }
        Write-Host 'Instalando Python 3.13 para o usuario atual pelo WinGet...'
        & winget.exe install --id Python.Python.3.13 --exact --scope user --source winget
        if ($LASTEXITCODE -ne 0) { throw 'O WinGet nao concluiu a instalacao do Python.' }
        $python = Find-ArenaPython
        if (!$python) { throw 'Reabra o PowerShell e repita o comando para localizar o Python.' }
    }
    $tmp = Join-Path ([IO.Path]::GetTempPath()) ('arena-' + [guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $tmp | Out-Null
    try {
        $zip = Join-Path $tmp 'arena.zip'
        Invoke-WebRequest -UseBasicParsing 'https://codeload.github.com/linikerperes/arena-de-ideias/zip/refs/heads/main' -OutFile $zip
        Expand-Archive -LiteralPath $zip -DestinationPath $tmp
        $dir = Join-Path $tmp 'arena-de-ideias-main'
        & $python -X utf8 -B -m unittest discover -s $dir -p 'test_*.py'
        if ($LASTEXITCODE -ne 0) { throw 'Falha nos testes. Instalacao cancelada.' }
        $scriptFile = Join-Path $dir 'instalar.py'
        & $python -X utf8 -B $scriptFile
        if ($LASTEXITCODE -ne 0) { throw 'Instalacao incompleta. Veja os avisos acima.' }
        & $python -X utf8 -B $scriptFile --verificar
        if ($LASTEXITCODE -ne 0) { throw 'Falha na verificacao.' }
    } finally {
        Remove-Item -LiteralPath $tmp -Recurse -Force
    }
}
