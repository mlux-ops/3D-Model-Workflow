$ErrorActionPreference = 'Stop'
$root = Join-Path (Get-Location) 'output/wieland1529_tile_refinement_20261122/agents/xhigh_south_house'
$files = @('REVISED_SCHEMES.md','CURRENT_HOUSE_PALETTE.md','R05_SOUTH_BATH3_COMPOSITION_DETAIL.md')
$broken = @()
foreach ($name in $files) {
  $full = Join-Path $root $name
  $body = Get-Content -LiteralPath $full -Raw -Encoding UTF8
  $lineCount = $body.Split([char]10).Count
  $links = [regex]::Matches($body, '\]\(([^)]+)\)')
  $localCount = 0
  foreach ($match in $links) {
    $dest = $match.Groups[1].Value
    if ($dest -match '^https?://' -or $dest -match '^#' -or $dest -match '^mailto:') { continue }
    $baseDest = ($dest -split '#')[0]
    if ([string]::IsNullOrWhiteSpace($baseDest)) { continue }
    $localCount += 1
    $resolved = Join-Path (Split-Path $full -Parent) $baseDest
    if (-not (Test-Path -LiteralPath $resolved)) {
      $broken += "$name => $dest"
    }
  }
  Write-Output ("{0}: {1} chars / {2} lines / {3} checked local links" -f $name, $body.Length, $lineCount, $localCount)
}
$house = Get-Content -LiteralPath (Join-Path $root 'CURRENT_HOUSE_PALETTE.md') -Raw -Encoding UTF8
$seen = [regex]::Matches($house, '^\| \*\*(N Primary|N Bath 2|N Bath 3|N Bath 4|N Main Powder|N Lower Powder|S Primary|S Bath 2|S Bath 3|S Bath 4|S Powder)\*\* \|', 'Multiline')
Write-Output ("House matrix room rows: {0} of 11" -f $seen.Count)
if ($broken.Count -gt 0) {
  Write-Output 'BROKEN LOCAL LINKS:'
  $broken | ForEach-Object { Write-Output $_ }
}
if ($broken.Count -gt 0 -or $seen.Count -ne 11) { exit 1 }
Write-Output 'PASS: no broken local Markdown links; 11 distinct room rows present.'

