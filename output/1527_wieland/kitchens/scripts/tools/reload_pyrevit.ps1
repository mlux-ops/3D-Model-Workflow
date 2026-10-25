# Triggers pyRevit "Reload" in the running Revit 2025 through Windows UI Automation (ribbon tab
# "pyRevit", then the "Reload" button). Leaves the model open. Takes ~20-40 s.
Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$proc = Get-Process Revit -ErrorAction SilentlyContinue | Where-Object { $_.MainWindowHandle -ne 0 } | Select-Object -First 1
if (-not $proc) { Write-Output "NO_REVIT_WINDOW"; exit 2 }
$root = [System.Windows.Automation.AutomationElement]::FromHandle($proc.MainWindowHandle)

function Find-ByName($parent, $name, $type) {
    $c1 = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::NameProperty, $name)
    $c2 = New-Object System.Windows.Automation.PropertyCondition([System.Windows.Automation.AutomationElement]::ControlTypeProperty, $type)
    $and = New-Object System.Windows.Automation.AndCondition($c1, $c2)
    return $parent.FindFirst([System.Windows.Automation.TreeScope]::Descendants, $and)
}
function Invoke-El($el) {
    try { $el.GetCurrentPattern([System.Windows.Automation.InvokePattern]::Pattern).Invoke(); return $true } catch {}
    try { $el.GetCurrentPattern([System.Windows.Automation.SelectionItemPattern]::Pattern).Select(); return $true } catch {}
    try { $el.GetCurrentPattern([System.Windows.Automation.ExpandCollapsePattern]::Pattern).Expand(); return $true } catch {}
    return $false
}

$tab = Find-ByName $root "pyRevit" ([System.Windows.Automation.ControlType]::TabItem)
if (-not $tab) { $tab = Find-ByName $root "pyRevit" ([System.Windows.Automation.ControlType]::Button) }
if (-not $tab) { Write-Output "NO_PYREVIT_TAB"; exit 3 }
Invoke-El $tab | Out-Null
Start-Sleep -Seconds 2

$btn = Find-ByName $root "Reload" ([System.Windows.Automation.ControlType]::Button)
if (-not $btn) { Write-Output "NO_RELOAD_BUTTON"; exit 4 }
Invoke-El $btn | Out-Null
Write-Output "RELOAD_CLICKED $(Get-Date -Format o)"
