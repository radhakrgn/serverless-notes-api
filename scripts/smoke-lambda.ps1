param(
    [string]$FunctionName = "serverless-notes-api"
)

$ErrorActionPreference = "Stop"

$smokeId = "p1-smoke-" + [guid]::NewGuid().ToString("N")
$eventFile = Join-Path $env:TEMP "$smokeId-event.json"
$resultFile = Join-Path $env:TEMP "$smokeId-result.json"

try {
    @{
        httpMethod = "GET"
        resource = "/notes"
        requestContext = @{
            authorizer = @{ claims = @{ sub = $smokeId } }
        }
    } | ConvertTo-Json -Depth 6 -Compress |
        Set-Content -LiteralPath $eventFile -Encoding ascii

    $metadataJson = aws lambda invoke --function-name $FunctionName --region ca-central-1 --payload "fileb://$eventFile" --output json --no-cli-pager $resultFile
    if ($LASTEXITCODE -ne 0) {
        throw "AWS CLI invocation failed. See the CLI error above."
    }

    $metadata = $metadataJson | ConvertFrom-Json
    $result = Get-Content -LiteralPath $resultFile -Raw | ConvertFrom-Json

    if ($metadata.StatusCode -ne 200 -or $metadata.FunctionError) {
        throw "Lambda invocation failed: $($metadata.FunctionError)"
    }
    if ($result.statusCode -ne 200) {
        throw "Handler returned status $($result.statusCode) instead of 200."
    }

    $body = $result.body | ConvertFrom-Json
    if ($body.notes -isnot [array] -or $body.notes.Count -ne 0 -or $null -ne $body.next_after) {
        throw "Expected an empty notes list and a null pagination cursor."
    }

    Write-Output "PASS: deployed Lambda queried DynamoDB for a synthetic user."
}
finally {
    Remove-Item -LiteralPath $eventFile, $resultFile -ErrorAction SilentlyContinue
}
