# PowerShell 7. Only for the separately provisioned QA server in the runbook.
param(
  [Parameter(Mandatory)][ValidateRange(1,2147483647)][int]$CompanyId,
  [Parameter(Mandatory)][ValidateSet('S18','P18','IG','MIX','DISC','ROUND')][string]$Case
)
$ErrorActionPreference = 'Stop'
$base = 'http://127.0.0.1:8013/api/v1'
$ref = "CMHP-QA3-$Case"
$draft = Get-Content -Raw -LiteralPath (Join-Path $PSScriptRoot 'drafts.json') | ConvertFrom-Json |
    Where-Object { $_.number -ceq $ref }
if (!$draft) { throw 'Unknown fixture.' }
$csrf = Invoke-RestMethod "$base/auth/csrf/" -SessionVariable qaSession -MaximumRedirection 0 -NoProxy
$cred = Get-Credential -Message 'Use the local disposable QA3 operator only'
$auth = Invoke-RestMethod "$base/auth/login/" -WebSession $qaSession -Method Post -MaximumRedirection 0 -NoProxy -Headers @{'X-CSRFToken'=$csrf.csrfToken} -ContentType 'application/json' -Body (@{username=$cred.UserName;password=$cred.GetNetworkCredential().Password} | ConvertTo-Json)
$cred = $null
$endpoint = "$base/companies/$CompanyId/invoice-scanner/"
$headers = @{Authorization="Bearer $($auth.access)"}
function Invoke-ScannerQARequest([hashtable]$Body) {
  Invoke-RestMethod $endpoint -Headers $headers -Method Post -MaximumRedirection 0 -NoProxy -ContentType 'application/json' -Body ($Body | ConvertTo-Json -Depth 8) -TimeoutSec 120
}
$info = Invoke-RestMethod $endpoint -Headers $headers -MaximumRedirection 0 -NoProxy
if ($info.code -cne 'QA3' -or $info.company -cne 'CMHP PHARMA TEST' -or !$info.education -or !$info.enabled) {
  throw 'Expected QA3 and only CMHP PHARMA TEST. Stop.'
}
$row = $info.rows | Where-Object { $_.data.number -eq $ref }
if (!$row) { $row = Invoke-ScannerQARequest @{action='save';bill=$draft} }
if ($row.status -ne 'Draft') { throw 'Already attempted. Review history and Day Book. Never resend.' }
$identity = @{id=$row.id;version=$row.version}
$preview = Invoke-ScannerQARequest ($identity + @{action='preview'})
if ($preview.bill.reference -cne $ref -or $preview.bill.company -cne 'CMHP PHARMA TEST') { throw 'Preview mismatch.' }
$preview.bill | ConvertTo-Json -Depth 6
if ((Read-Host "Compare to expected.json. Type POST $ref to post once to the disposable company") -cne "POST $ref") {
  Write-Output 'Stopped at preview.'
  return
}
$result = Invoke-ScannerQARequest ($identity + @{action='post';confirmed=$true;token=$preview.token})
if ($result.status -ne 'Posted' -or !$result.voucher) { throw 'Unverified. Do not resend.' }
Write-Output "$ref verified as voucher $($result.voucher)"
