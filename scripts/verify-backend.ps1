# Run from any directory after installing backend/requirements-dev.txt.
$ErrorActionPreference = 'Stop'
$backend = (Resolve-Path "$PSScriptRoot/../backend").Path
$python = Join-Path $backend '.venv/Scripts/python.exe'
$chrome = "$env:ProgramFiles/Google/Chrome/Application/chrome.exe"
if (-not (Test-Path $chrome)) { $chrome = "${env:ProgramFiles(x86)}/Microsoft/Edge/Application/msedge.exe" }
if (-not (Test-Path $chrome)) { throw 'Install Chrome or Edge for the documentation rendering check.' }
$temp = New-Item -ItemType Directory -Path (Join-Path ([IO.Path]::GetTempPath()) ([guid]::NewGuid()))
$port = 18731
$url = "http://127.0.0.1:$port"
# Credential isolation only affects this verification process and its children.
Get-ChildItem Env:AWS_* | Remove-Item
$env:AWS_SHARED_CREDENTIALS_FILE = "$temp/no-credentials"
$env:AWS_CONFIG_FILE = "$temp/no-config"
$env:AWS_EC2_METADATA_DISABLED = 'true'
$env:DOCUMENT_STORAGE_DIR = "$temp/documents"
$server = Start-Process $python -ArgumentList '-m','uvicorn','app.main:app','--port',"$port" -WorkingDirectory $backend -PassThru -NoNewWindow
try {
    $deadline = (Get-Date).AddSeconds(15)
    do {
        if ($server.HasExited) { throw 'Verification server failed to start.' }
        try { $root = Invoke-RestMethod "$url/"; break } catch {
            if ((Get-Date) -gt $deadline) { throw }
            Start-Sleep -Milliseconds 200
        }
    } while ($true)
    $health = Invoke-RestMethod "$url/api/v1/health"
    if ($root.message -ne 'Welcome to FormSaathi API' -or $root.version -ne '1.0.0' -or $health.application -ne 'FormSaathi' -or $health.status -ne 'healthy' -or $health.version -ne '1.0.0') { throw 'Unexpected payload; this check expects .env.example defaults.' }
    $root, $health | ForEach-Object { $_ | ConvertTo-Json -Compress }
    $schema = Invoke-RestMethod "$url/openapi.json"
    if (-not $schema.paths.'/api/v1/health'.get) { throw 'Health operation missing from OpenAPI.' }
    & $python -c "import sys,pymupdf; d=pymupdf.open(); d.new_page().insert_text((30,30),'Government scheme verification document'); d.save(sys.argv[1])" "$temp/scheme.pdf"
    if ($LASTEXITCODE -ne 0) { throw 'PDF fixture generation failed.' }
    $meta = curl.exe --fail --silent --show-error -F "file=@$temp/scheme.pdf;type=application/pdf" "$url/api/v1/documents/upload" | ConvertFrom-Json
    if ($meta.processing_status -ne 'completed') { throw 'Upload failed.' }
    $docUrl = "$url/api/v1/documents/$($meta.document_id)"
    $content = Invoke-RestMethod "$docUrl/content"
    if ($content.pages[0].extracted_text.Trim() -ne 'Government scheme verification document') { throw 'Text mismatch.' }
    if ((Invoke-WebRequest -UseBasicParsing -Method Delete $docUrl).StatusCode -ne 204) { throw 'Delete failed.' }
    if ((Get-ChildItem $env:DOCUMENT_STORAGE_DIR -Recurse -File).Count) { throw 'Stored data remained after deletion.' }
    Write-Output 'Live PDF upload, extraction, retrieval and deletion passed'
    foreach ($page in 'docs','redoc') {
        $browser = Start-Process $chrome -ArgumentList '--headless','--disable-gpu','--no-first-run',"`"--user-data-dir=$temp/profile`"",'--virtual-time-budget=20000','--dump-dom',"$url/$page" -RedirectStandardOutput "$temp/dom.html" -RedirectStandardError "$temp/browser.log" -Wait -PassThru
        $dom = Get-Content "$temp/dom.html" -Raw
        if ($dom -notmatch '/api/v1/health') { throw "Missing rendered health operation in /$page" }
        if ($dom -notmatch '/api/v1/documents/upload') { throw "Missing rendered upload operation in /$page" }
        Write-Output "/$page rendered the health operation"
    }
} finally {
    if (-not $server.HasExited) { taskkill /PID $server.Id /T /F | Out-Null }
    Remove-Item $temp -Recurse -Force
}
