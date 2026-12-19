# V2-24b on the Uzbekistan PC (the creator, 19 Dec 2026: "after uzbekistan seeds reach 10M cap stop it from that pc").
# Every 5 minutes: a seed whose home phase has ended (LIB-0.99_home_<seed>.json written, at the 10M cap or on reaching
# the criterion) has its job stopped before the later phases. When all six are stopped: ALL_STOPPED.txt.
param([switch]$DryRun)
$d = 'E:\mindlab\brain_v2\V224b\output'
$log = "$d\watch_v224b.log"
$seeds = 1, 2, 5, 6, 7, 8
$stopped = @{}
while ($true) {
  foreach ($s in $seeds) {
    if ($stopped[$s]) { continue }
    if (Test-Path "$d\LIB-0.99_home_$s.json") {
      $p = Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match "v224b\.py job $s 0\.99" }
      foreach ($x in $p) {
        if ($DryRun) { "would stop seed $s pid $($x.ProcessId)" } else { Stop-Process -Id $x.ProcessId -Force -ErrorAction SilentlyContinue }
      }
      $stopped[$s] = $true
      if (-not $DryRun) { Add-Content $log "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') seed $s home ended; job stopped (pids $($p.ProcessId -join ','))" }
    }
  }
  if ($DryRun) { "home ended: " + (($seeds | Where-Object { $stopped[$_] }) -join ','); break }
  if ($stopped.Count -eq $seeds.Count) {
    Add-Content $log "$(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') all six stopped"
    Set-Content "$d\ALL_STOPPED.txt" (Get-Date -Format 'yyyy-MM-dd HH:mm:ss')
    break
  }
  Start-Sleep 300
}
