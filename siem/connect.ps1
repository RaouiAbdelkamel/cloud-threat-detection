param([string]$App,[string]$Web)
$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
if($App -and $Web){@{app=$App; web=$Web} | ConvertTo-Json | Set-Content local/ips.json}
$ips=Get-Content local/ips.json -Raw | ConvertFrom-Json
foreach($node in 'app','web') {
    $ip=[ipaddress]::Parse($ips.$node).IPAddressToString
    $opts=@('-o','BatchMode=yes','-o','ConnectTimeout=12','-o','StrictHostKeyChecking=accept-new','-o','UserKnownHostsFile=local/known_hosts','-i',"$HOME\.ssh\cloudsoc-paris")
    $hostName=ssh @opts "ubuntu@$ip" hostname
    if($LASTEXITCODE -or $hostName -ne "cloudsoc-$node"){throw "Vérifier l’IP de $node et son démarrage"}
    $opts+=@('-o','ServerAliveInterval=30','-o','ExitOnForwardFailure=yes','-N','-R','127.0.0.1:1514:127.0.0.1:1514','-R','127.0.0.1:1515:127.0.0.1:1515',"ubuntu@$ip")
    $proc=Start-Process -FilePath ssh.exe -WindowStyle Hidden -ArgumentList $opts -WorkingDirectory $PWD.Path -PassThru -RedirectStandardError "$PWD/local/$node-ssh.log"
    Start-Sleep -Seconds 3
    if($proc.HasExited){Get-Content "local/$node-ssh.log";throw "Tunnel $node indisponible"}
    $proc.Id | Set-Content "local/$node.pid"
    Write-Output "$node - tunnel SSH ouvert"
}
