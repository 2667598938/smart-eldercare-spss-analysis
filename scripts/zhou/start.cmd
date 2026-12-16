@echo off
setlocal
pushd "%~dp0" || exit /b 1
echo Preparing a fresh local SPSS work folder. No installer or network required.
powershell.exe -NoLogo -NoProfile -Command "$ErrorActionPreference='Stop'; $here=(Get-Location).Path; $dir=Join-Path $here ('run_'+(Get-Date -Format 'yyyyMMdd_HHmmss_fff')); $files=@('demographics_numeric.csv','items_numeric.csv','run_in_spss.sps'); foreach($f in $files){if(!(Test-Path -LiteralPath $f)){throw ('Missing '+$f)}}; $hashes=@('fad4f5cd79b79310e71292db9a411f2968d6c61029bbdf034dea0b9ec837ecd4','5ad6e72998ad62d0921ab7dbae1a633ebd719fabef4d1507e0dfe21f9097a045'); for($i=0;$i -lt 2;$i++){$f=$files[$i]; if((Get-FileHash -LiteralPath $f -Algorithm SHA256).Hash -ne $hashes[$i]){throw ('Changed input, extract the original again: '+$f)}; $rows=Import-Csv -LiteralPath $f; if($rows.Count -ne 200 -or ($rows.id | Sort-Object -Unique).Count -ne 200){throw ('Invalid IDs in '+$f)}}; $null=New-Item -ItemType Directory -Path $dir; Copy-Item -LiteralPath $files[0],$files[1] -Destination $dir; $s=[IO.File]::ReadAllText((Join-Path $here $files[2])); $q=[string][char]39; $cd='CD '+$q+'C:\zhou'+$q+'.'; if(($s -split '[\r\n]+')[1] -cne $cd){throw 'Check line 2 of run_in_spss.sps. Restore the original template.'}; $s=$s.Replace($cd,('CD '+$q+$dir.Replace($q,$q+$q)+$q+'.')); $target=Join-Path $dir $files[2]; [IO.File]::WriteAllText($target,$s,(New-Object Text.UTF8Encoding($true))); Write-Host $target; Invoke-Item -LiteralPath $dir; try {Invoke-Item -LiteralPath $target} catch {Write-Host 'In IBM SPSS choose File - Open - Syntax. Open run_in_spss.sps in the new folder.'}"
if errorlevel 1 (
  echo Check the message above. Re-extract original inputs if missing or changed.
  pause
  popd
  exit /b 1
)
echo In IBM SPSS, choose Run - All. Review warnings and errors in the Viewer.
pause
popd
endlocal
