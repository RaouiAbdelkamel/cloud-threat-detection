"""Traitement local en mode simulation. Aucune API de modification AWS."""
import json, sys, re, hashlib, subprocess, time
import urllib.request, urllib.parse
from pathlib import Path
from datetime import datetime,timezone
out=Path(__file__).parent/'incidents'
out.mkdir(exist_ok=True)
secret=Path(__file__).resolve().parents[1]/'local'/'telegram.json'
last_sent={}

def notify(item):
    """Envoie au plus un message par regle toutes les 5 minutes."""
    rid=item['rule_id']
    if not secret.exists() or time.monotonic()-last_sent.get(rid,-300)<300:
        return
    try:
        cfg=json.loads(secret.read_text(encoding='utf-8-sig'))
        text=(f"CloudSOC - alerte {rid}\nAgent : {item.get('agent')}\n"
              f"Evenement : {item.get('event') or '-'}\n{item['recommendation']}")
        body=urllib.parse.urlencode({'chat_id':cfg['chat_id'],'text':text}).encode()
        urllib.request.urlopen(f"https://api.telegram.org/bot{cfg['token']}/sendMessage",body,timeout=10).close()
        last_sent[rid]=time.monotonic()
    except Exception as error:
        # Ne pas afficher l'URL : elle contient le token.
        print('Telegram indisponible :',type(error).__name__,file=sys.stderr)

def inputs():
    if '--watch' not in sys.argv:
        yield from sys.stdin
        return
    with subprocess.Popen(['docker','exec','cloudsoc-wazuh.manager-1','tail','-n','20000','-F',
                           '/var/ossec/logs/alerts/alerts.json'],stdout=subprocess.PIPE) as stream:
        yield from stream.stdout

for line in inputs():
    try:
        alert=json.loads(line)
    except (ValueError,UnicodeError):
        continue
    rule=alert.get('rule',{})
    rid=str(rule.get('id',''))
    if 'cloud_lab' not in rule.get('groups',[]) or int(rule.get('level',0))<8 or not re.fullmatch(r'1001[0-9]{2}',rid):
        continue
    action={'100105':'Vérifier le propriétaire et la justification de la clé.',
            '100110':'Vérifier le blocage des accès publics S3.',
            '100116':'Vérifier les journaux SSH et les sources autorisées.',
            '100117':'Faire valider la session conteneur par son responsable.'}.get(rid,'Examiner la chronologie dans Wazuh.')
    now=datetime.now(timezone.utc)
    item=dict(dry_run=True,time=now.isoformat(),rule_id=rid,agent=alert.get('agent',{}).get('name'),recommendation=action)
    src=alert.get('id')
    if src:
        item['alert_time']=alert.get('timestamp')
        item['event']=alert.get('data',{}).get('aws',{}).get('eventName')
    report=out/((hashlib.sha256(str(src).encode()).hexdigest()[:18] if src else now.strftime('%Y%m%dT%H%M%S%f'))+'-'+rid+'.json')
    if report.exists():
        continue
    report.write_text(json.dumps(item,ensure_ascii=False,indent=2),encoding='utf-8')
    print(report.name)
    notify(item)
