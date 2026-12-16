param([string]$Kind)
$cmds = switch ($Kind) {
  'orig' { @('Get-Content texts/t4.txt -Raw') }
  'char' { @('uv run noise.py texts/t4.txt --type char --level 0.2 --seed 42', 'uv run noise.py texts/t4.txt --type char --level 0.4 --seed 42') }
  'word' { @('uv run noise.py texts/t4.txt --type word --level 0.2 --seed 42', 'uv run noise.py texts/t4.txt --type word --level 0.4 --seed 42') }
}
foreach ($c in $cmds) { Write-Host "`n> $c" -ForegroundColor Yellow; Invoke-Expression $c; Write-Host "" }
