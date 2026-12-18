param([string]$From)
Set-Location $PSScriptRoot
$runtime = (Get-Command python -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
if ($From) {
    & $runtime -X utf8 bao_cao.py --from $From
} else {
    & $runtime -X utf8 bao_cao.py --run
}
exit $LASTEXITCODE
