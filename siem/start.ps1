$ErrorActionPreference='Stop'
Set-Location (Split-Path $PSScriptRoot)
$compose='siem/wazuh-docker/single-node/docker-compose.yml'
function Invoke-CloudSocCompose {
    docker compose -p cloudsoc -f $compose @args
    if($LASTEXITCODE -ne 0){ throw "Docker Compose : $args" }
}
Invoke-CloudSocCompose up -d
Start-Sleep -Seconds 25
$ready=$false
for ($i=0;$i -lt 60;$i++) {
    docker compose -p cloudsoc -f $compose exec -T wazuh.manager test -f /var/ossec/etc/ossec.conf
    if($LASTEXITCODE -eq 0){$ready=$true;break}
    Start-Sleep -Seconds 2
}
if (!$ready){throw 'Gestionnaire indisponible'}
Invoke-CloudSocCompose cp local/trusted_ips wazuh.manager:/var/ossec/etc/lists/trusted_ips
Invoke-CloudSocCompose cp siem/rules/cloud_rules.xml wazuh.manager:/var/ossec/etc/rules/cloud_rules.xml
Invoke-CloudSocCompose exec -T wazuh.manager sh -c 'cd /var/ossec/etc && chown root:wazuh lists/trusted_ips rules/cloud_rules.xml && chmod 640 lists/trusted_ips rules/cloud_rules.xml && /var/ossec/bin/wazuh-analysisd -t'
Invoke-CloudSocCompose exec -T wazuh.manager /var/ossec/bin/wazuh-control restart
