$ErrorActionPreference='Stop'
$p='C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\d03-calibration-f13d34a7'
$q='C:\Users\T_hei\MHRN-Alpha7-Git-QA-20270101\overnight-qa-20270101'
$py='F:\MHRN-runtime-20261230\Scripts\python.exe'
$commit='c29bba924ad179aa61e5390047adc3369c24672b'
$junit=Join-Path $q 'pytest-d03-c29bba92.junit.xml'
$frozen=Join-Path $q 'd03-frozen-c29bba92.json'
$out=Join-Path $q 'EXP-LOCAL-D03-GAIN-FIX01-20270101'
if((Test-Path $frozen) -or (Test-Path $out)){throw 'One-use corrected run path already exists'}
Set-Location $p
$env:PYTHONUTF8='1'
$proc=Get-CimInstance Win32_Process -Filter 'ProcessId=30952'
if($null -ne $proc){if($proc.CommandLine -notlike '*pytest-d03-c29bba92.junit.xml*'){throw 'QA process identity mismatch'}; Write-Output 'Waiting for exact full regression parent PID30952'; Wait-Process -Id 30952 -Timeout 600 -ErrorAction Stop}
if(!(Test-Path $junit)){throw 'No complete full regression JUnit'}
[xml]$xml=Get-Content -LiteralPath $junit -Raw
$suite=$xml.testsuites.testsuite
if($null -eq $suite){$suite=$xml.testsuite}
if($null -eq $suite -or [int]$suite.failures -ne 0 -or [int]$suite.errors -ne 0 -or ([int]$suite.tests-[int]$suite.skipped) -lt 2929){throw 'Full regression did not pass; no freeze or run'}
Write-Output ('Full regression passed: '+([int]$suite.tests-[int]$suite.skipped)+' tests; skips '+$suite.skipped)
if((git rev-parse HEAD).Trim() -ne $commit){throw 'Source mismatch'}
$dirty=git status --porcelain
if($dirty){if(($dirty -ne ' M tests/test_baseline.json') -or ((git hash-object tests/test_baseline.json).Trim() -ne '081273abbbbedad82b434dadfeea5240cb35bd62')){throw 'Unexpected dirty source'}; git restore --worktree -- tests/test_baseline.json; if($LASTEXITCODE -ne 0){throw 'Baseline stat restoration failed'}}
if(git status --porcelain){throw 'Source remains dirty'}
& $py -m src.research.d03_gain_diagnostic freeze --junit $junit --commit $commit --out $frozen
if($LASTEXITCODE -ne 0){throw 'Source bound freeze failed'}
$old=Get-Content -LiteralPath (Join-Path $q 'd03-frozen-e6c314ed.json') -Raw | ConvertFrom-Json
$new=Get-Content -LiteralPath $frozen -Raw | ConvertFrom-Json
if($old.protocol_sha256 -ne $new.protocol_sha256 -or ($old.protocol|ConvertTo-Json -Depth 100 -Compress) -cne ($new.protocol|ConvertTo-Json -Depth 100 -Compress)){throw 'Scientific protocol changed; no run'}
$hash=(Get-FileHash $frozen -Algorithm SHA256).Hash.ToLowerInvariant()
Write-Output ('Fresh corrected one-use freeze SHA256 '+$hash+'; identical protocol SHA '+$new.protocol_sha256)
if(Test-Path "$q\D03-fix01-live.html"){throw 'Corrected viewer already exists'}
$monitor=Start-Process -FilePath $py -WorkingDirectory $q -ArgumentList ('"'+$q+'\d03-live-file-monitor-fix01.py"') -RedirectStandardOutput (Join-Path $q 'd03-fix01-live.stdout.log') -RedirectStandardError (Join-Path $q 'd03-fix01-live.stderr.log') -WindowStyle Hidden -PassThru
Write-Output ('Read-only monitor PID '+$monitor.Id)
$run=Start-Process -FilePath $py -WorkingDirectory $p -ArgumentList ('-m src.research.d03_gain_diagnostic run --frozen "'+$frozen+'" --sha256 '+$hash+' --output "'+$out+'"') -RedirectStandardOutput (Join-Path $q 'd03-c29bba92.stdout.log') -RedirectStandardError (Join-Path $q 'd03-c29bba92.stderr.log') -WindowStyle Hidden -PassThru
Write-Output ('Corrected D03 run PID '+$run.Id)
Start-Sleep -Seconds 2
$edge='C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe';$page=Join-Path $q 'D03-fix01-live.html'
if((Test-Path $edge) -and (Test-Path $page)){Start-Process -FilePath $edge -ArgumentList ('--new-tab "'+([uri]$page).AbsoluteUri+'"') -WindowStyle Normal;Write-Output 'Opened real local read-only progress in Edge.'}
Wait-Process -Id $run.Id -Timeout 11000 -ErrorAction Stop
Write-Output 'D03 process exited; result must be independently reviewed.'