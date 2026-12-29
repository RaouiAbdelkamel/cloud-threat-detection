"""Génère les vues de contrôle à partir des sorties réelles, sans exporter de secrets."""
import json,subprocess,html,datetime,sys
from pathlib import Path
folder=Path(__file__).resolve().parent
root=folder.parent
def run(*args):
    return subprocess.check_output(args,cwd=root,encoding='utf-8',errors='replace').strip()
def manager(*args):
    return run('docker','exec','cloudsoc-wazuh.manager-1',*args)
def app(cmd):
    ip=json.loads((root/'local/ips.json').read_text())['app']
    return run('ssh','-o','BatchMode=yes','-o','StrictHostKeyChecking=yes','-o','UserKnownHostsFile=local/known_hosts','-i',str(Path.home()/'.ssh/cloudsoc-paris'),'ubuntu@'+ip,cmd)
now=datetime.datetime.now().astimezone().strftime('%d/%m/%Y  ·  %H:%M %z')
def view(num,title,lead,sections):
    body=''.join(f'<section><h2>{html.escape(h)}</h2><pre>{html.escape(content)}</pre></section>' for h,content in sections)
    (folder/f'preuve-{num}.html').write_text(f"""<!doctype html><html lang="fr"><meta charset="utf-8"><title>{title}</title>
    <style>*{{box-sizing:border-box}}body{{margin:0;background:#f4f7fa;color:#122c46;font:18px "Segoe UI",sans-serif}}main{{padding:35px 42px;width:1060px;max-width:100%}}header{{font-size:15px;font-weight:700;letter-spacing:1.5px;color:#19685f;border-top:5px solid #148278;padding-top:13px}}time{{float:right;letter-spacing:0;font-weight:500;color:#4d6678}}h1{{margin:18px 0 6px;font-size:34px;font-weight:650}}p{{margin:0 0 21px;color:#385469}}section{{background:#102942;color:#eff7fa;margin:14px 0;border-radius:8px;padding:16px 23px}}h2{{font-size:16px;margin:0 0 9px;color:#86e1d0}}pre{{font:16px/1.43 Consolas,monospace;margin:0;white-space:pre-wrap}}footer{{font-size:14px;color:#526677}}</style>
    <main><header><time>{now}</time>CLOUDSOC &nbsp; / &nbsp; PARIS &nbsp; / &nbsp; {num:02d}</header><h1>{title}</h1><p>{lead}</p>{body}<footer>Vue locale de vérification · Sorties du projet · Informations sensibles omises</footer></main></html>""",encoding='utf-8')
containers=run('docker','ps','--filter','name=cloudsoc','--format','{{.Image}}   {{.Status}}')
agents=manager('/var/ossec/bin/agent_control','-l').split('List of agentless')[0].strip()
assert agents.count('IP: any, Active')==2,agents
view(8,'Wazuh sur Docker Desktop','Les deux agents EC2 transmettent leurs événements au gestionnaire local.',[
('Conteneurs du projet  /  docker ps',containers),('Agents  /  agent_control -l',agents)])
srv=app("""hostname; cloud-init status; for s in nginx docker falco-modern-bpf wazuh-agent; do printf '%-24s' "$s"; systemctl is-active "$s"; done; sudo grep queue_size /var/ossec/etc/ossec.conf | xargs""")
aws=app("""sudo grep 'aws-s3:' /var/ossec/logs/ossec.log | grep -E 'Starting fetching|Executing Bucket|Fetching logs finished' | tail -4 | sed -E 's/^.* ([0-9]+:[0-9]+:[0-9]+) wazuh-modulesd:aws-s3: INFO: /\\1   /;s/Bucket: [^,]*, //g'""")
view(9,'Services de la machine applicative','Falco surveille les conteneurs. Le module AWS de l’agent lit les journaux déposés dans S3.',[
('cloudsoc-app  /  systemctl is-active',srv),('Journal de collecte AWS  /  heures UTC',aws)])
stats={}
for k in ['data.aws.source:cloudtrail','data.aws.source:vpc','rule.id:100101']:
    response=json.loads(manager('sh','-c','curl -fsS -u "$INDEXER_USERNAME:$INDEXER_PASSWORD" --cacert /etc/ssl/root-ca.pem "https://wazuh.indexer:9200/wazuh-alerts-*/_count?q='+k+'"'))
    assert response['_shards']['failed']==0
    stats[k]=response['count']
health=manager('sh','-c','curl -fsS -u "$INDEXER_USERNAME:$INDEXER_PASSWORD" --cacert /etc/ssl/root-ca.pem "https://wazuh.indexer:9200/_cat/indices/wazuh-alerts*?h=health,index,docs.count"')
view(10,'Événements AWS indexés','Les compteurs mesurent les documents présents dans Wazuh au moment du contrôle.',[
('Wazuh Indexer  /  _cat/indices',health),('Requêtes  /  wazuh-alerts-*/_count','\n'.join(f'{k:35s} {v:>8}' for k,v in stats.items())),
('Interprétation','La règle 100101 signale une activité du compte racine.\nCe signal seul ne prouve pas une compromission.')])
tests=run(sys.executable,'siem/test.py')
lines=[s.split() for s in tests.splitlines() if s.endswith(' OK')]
assert len(lines)==9
view(11,'Neuf tests de détection','Wazuh Logtest analyse des événements JSON fictifs. Aucun appel AWS offensif n’est exécuté.',[
('python siem/test.py','Événement                     Attendu      Observé     Résultat\n'+'\n'.join(f'{e:30s}{a:13s}{b:12s}{c}' for e,a,b,c in lines))])
reports=[json.loads(p.read_text(encoding='utf8')) for p in (root/'soar/incidents').glob('*.json')]
real=[r for r in reports if r.get('agent')=='cloudsoc-app']
test=next(r for r in reports if r.get('agent')=='TEST-LOCAL')
view(12,'Réponse en mode simulation','Le script local produit des fiches de triage. Il ne modifie aucune ressource AWS.',[
('Fiches issues de Wazuh',f"Source : cloudsoc-app\nFiches enregistrées : {len(real)}\nSimulation : {all(r['dry_run'] for r in real)}"),('Exemple distinct  /  événement fictif',json.dumps(test,ensure_ascii=False,indent=2))])
print(stats, len(real), now)
print(srv,aws)
