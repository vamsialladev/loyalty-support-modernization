<#
.SYNOPSIS
  Read-only: Cloud Run's "billable instance time" per service and per day, from Cloud Monitoring (LIVE-10).

.DESCRIPTION
  This is the number Cloud Run bills with instance-based billing (CPU always on). Multiply by the list price per second
  to see what moved the spend cap: 1 vCPU and 1 GiB is about $0.000020 a second; 4 vCPU and 2 GiB about $0.000076.
  It only reads. The access token stays in memory and is never printed.

.EXAMPLE
  scripts\demo_billable_time.ps1 -Project PROJECT_ID -Start 2026-11-01T00:00:00Z -End 2026-12-01T00:00:00Z
#>
param(
  [Parameter(Mandatory = $true)][string]$Project,
  [string]$Start = (Get-Date -Day 1).ToString("yyyy-MM-ddT00:00:00Z"),
  [string]$End = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
)
$ErrorActionPreference = "Stop"
$token = (& gcloud auth print-access-token 2>$null)
if (-not $token) { throw "gcloud isn't signed in: run gcloud auth login" }
$query = [ordered]@{
  "filter"                         = 'metric.type="run.googleapis.com/container/billable_instance_time"'
  "interval.startTime"             = $Start
  "interval.endTime"               = $End
  "aggregation.alignmentPeriod"    = "86400s"
  "aggregation.perSeriesAligner"   = "ALIGN_SUM"
  "aggregation.crossSeriesReducer" = "REDUCE_SUM"
  "aggregation.groupByFields"      = "resource.label.service_name"
}
$qs = ($query.GetEnumerator() | ForEach-Object { [uri]::EscapeDataString($_.Key) + "=" + [uri]::EscapeDataString($_.Value) }) -join "&"
$url = "https://monitoring.googleapis.com/v3/projects/$Project/timeSeries?$qs"
$inv = [cultureinfo]::InvariantCulture  # 143,040, whatever the machine's locale
$reply = Invoke-RestMethod -Headers @{ Authorization = "Bearer $token" } -Uri $url
foreach ($series in $reply.timeSeries) {
  $service = $series.resource.labels.service_name
  $total = 0.0
  foreach ($point in ($series.points | Sort-Object { $_.interval.endTime })) {
    $seconds = [double]$point.value.doubleValue + [double]$point.value.int64Value
    $total += $seconds
    [string]::Format($inv, "{0}  {1,-14} {2,10:N0} s  ({3,6:N2} h)", $point.interval.endTime.Substring(0, 10), $service, $seconds, ($seconds / 3600))
  }
  [string]::Format($inv, "{0}: {1:N0} s in all ({2:N1} h)", $service, $total, ($total / 3600))
}
