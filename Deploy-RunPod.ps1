#Requires -Version 7.0
[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string]$VolumeId,

    [string]$Name,
    [string]$Region,
    [string]$ProfilePath = (Join-Path $PSScriptRoot 'runpod-endpoint.json'),
    [switch]$Apply
)

$ErrorActionPreference = 'Stop'
$endpointUri = 'https://api.runpod.io/v2/serverless'
$profile = Get-Content -LiteralPath $ProfilePath -Raw |
    ConvertFrom-Json -AsHashtable -Depth 40

if ($profile -isnot [System.Collections.IDictionary] -or $profile.type -ne 'LOAD_BALANCER') {
    throw 'The profile must define a RunPod load-balancing endpoint.'
}

$workers = $profile.workers
if ($workers -isnot [System.Collections.IDictionary] -or
    ($workers.min -isnot [long] -and $workers.min -isnot [int]) -or $workers.min -ne 0 -or
    ($workers.max -isnot [long] -and $workers.max -isnot [int]) -or $workers.max -lt 1) {
    throw 'Set workers.min to 0 and workers.max to at least 1.'
}

$network = $profile.mounts.network
if ($network -isnot [System.Collections.IList] -or $network.Count -ne 1 -or
    $network[0] -isnot [System.Collections.IDictionary]) {
    throw 'The profile must define one network volume.'
}
if ($VolumeId -ceq 'YOUR_NETWORK_VOLUME_ID' -or $VolumeId -notmatch '\A[A-Za-z0-9_-]+\z') {
    throw 'Enter your RunPod network volume ID.'
}
$network[0].volumeId = $VolumeId

if ($PSBoundParameters.ContainsKey('Name')) {
    if ([string]::IsNullOrWhiteSpace($Name)) {
        throw 'Enter a nonempty endpoint name.'
    }
    $profile.name = $Name.Trim()
}
if ($PSBoundParameters.ContainsKey('Region')) {
    if ([string]::IsNullOrWhiteSpace($Region)) {
        throw 'Enter the data center ID of your volume.'
    }
    $profile.dataCenterIds = @($Region.Trim())
}

$body = $profile | ConvertTo-Json -Depth 40
if (!$Apply) {
    $body
    return
}

if (![string]::IsNullOrWhiteSpace($env:RUNPOD_API_KEY)) {
    $apiToken = ConvertTo-SecureString -String $env:RUNPOD_API_KEY.Trim() -AsPlainText -Force
} elseif ([Console]::IsInputRedirected) {
    throw 'Set RUNPOD_API_KEY or enter the key in an interactive terminal.'
} else {
    $apiToken = Read-Host 'RunPod API key' -AsSecureString
}

try {
    if (!$apiToken -or $apiToken.Length -eq 0) {
        throw 'Enter your RunPod API key.'
    }
    $request = @{
        Uri = $endpointUri
        Method = 'Post'
        Authentication = 'Bearer'
        Token = $apiToken
        Headers = @{ Accept = 'application/json' }
        ContentType = 'application/json; charset=utf-8'
        Body = $body
        NoProxy = $true
        MaximumRedirection = 0
        TimeoutSec = 45
    }
    try {
        $created = Invoke-RestMethod @request
    } catch {
        if ($_.Exception.Response.StatusCode) {
            $statusCode = [int]$_.Exception.Response.StatusCode
            throw "RunPod returned HTTP $statusCode. Check the endpoint in RunPod before retrying."
        }
        throw 'RunPod did not confirm creation. Check the endpoint in RunPod before retrying.'
    }
    if (!$created.id) {
        throw 'RunPod did not return an endpoint ID. Check the endpoint in RunPod before retrying.'
    }
    $created | Select-Object id, name, requestUrls | ConvertTo-Json -Depth 10
} finally {
    if ($apiToken) {
        $apiToken.Dispose()
    }
}
