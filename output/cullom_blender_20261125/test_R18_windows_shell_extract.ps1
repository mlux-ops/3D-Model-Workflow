$ErrorActionPreference = "Stop"
$zip = (Resolve-Path "delivery_CONTEXT_R06\Cullom_Phase1_R18_Adjacent_Context_Release.zip").Path
$dest = Join-Path $env:TEMP "Cullom_R18_Shell_Test"
if (Test-Path $dest) { Remove-Item $dest -Recurse -Force }
New-Item -ItemType Directory -Path $dest | Out-Null
$shell = New-Object -ComObject Shell.Application
$src = $shell.NameSpace($zip)
$dst = $shell.NameSpace($dest)
if ($null -eq $src -or $null -eq $dst) { throw "Shell namespace could not open source ZIP or destination." }
$dst.CopyHere($src.Items(), 20)
for ($i=0; $i -lt 60; $i++) {
  Start-Sleep -Seconds 1
  $count = (Get-ChildItem $dest -Recurse -File -ErrorAction SilentlyContinue).Count
  if ($count -ge 47) { break }
}
$items = Get-ChildItem $dest -Recurse -File -ErrorAction SilentlyContinue
$blend = Join-Path $dest "Cullom_Phase1_R18_Adjacent_Context.blend"
Write-Output ("SHELL_COUNT=" + $items.Count)
Write-Output ("SHELL_TOTAL_BYTES=" + (($items | Measure-Object Length -Sum).Sum))
if (Test-Path $blend) { Get-FileHash $blend -Algorithm SHA256 }
