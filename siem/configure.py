from pathlib import Path
import json, secrets, sys
root=Path(__file__).resolve().parents[1]
priv=root/'local'
sys.path.insert(0,str(priv/'packages'))
import bcrypt, yaml
src=root/'siem/wazuh-docker/single-node'
cfg=src/'config'
file=priv/'wazuh.json'
if not file.exists():
    file.write_text(json.dumps({user:'Az7.'+secrets.token_hex(14) for user in ['admin','kibanaserver','wazuh-wui']},indent=2))
keys=json.loads(file.read_text())
dashboard=cfg/'wazuh_dashboard/wazuh.yml'
dashboard_db=yaml.safe_load(dashboard.read_text())
for host in dashboard_db['hosts']:
    for params in host.values():
        params['password']=keys['wazuh-wui']
dashboard.write_text(yaml.safe_dump(dashboard_db,sort_keys=False))
users=cfg/'wazuh_indexer/internal_users.yml'
db=yaml.safe_load(users.read_text())
for user in db:
    if user!='_meta':
        db[user]['hash']=bcrypt.hashpw(keys.get(user,secrets.token_hex(18)).encode(),bcrypt.gensalt(12)).decode()
users.write_text(yaml.safe_dump(db,sort_keys=False))
compose=src/'docker-compose.yml'
stack=yaml.safe_load(compose.read_text())
for name,svc in stack['services'].items():
    svc['restart']='unless-stopped'
    svc.pop('ports',None)
    for i,entry in enumerate(svc['environment']):
        k=entry.split('=',1)[0]
        if k in ['INDEXER_PASSWORD','API_PASSWORD','DASHBOARD_PASSWORD']:
            svc['environment'][i]=k+'='+keys[{'INDEXER_PASSWORD':'admin','API_PASSWORD':'wazuh-wui','DASHBOARD_PASSWORD':'kibanaserver'}[k]]
stack['services']['wazuh.dashboard']['ports']=['127.0.0.1:8443:5601']
mgr=stack['services']['wazuh.manager']
mgr['ports']=['127.0.0.1:1514:1514','127.0.0.1:1515:1515']
compose.write_text(yaml.safe_dump(stack,sort_keys=False))
conf=cfg/'wazuh_cluster/wazuh_manager.conf'
s=conf.read_text()
if 'etc/lists/trusted_ips' not in s:
    s=s.replace('</ruleset>','  <list>etc/lists/trusted_ips</list>\n  </ruleset>')
conf.write_text(s)
ip=json.loads((root/'terraform/terraform.tfvars.json').read_text())['admin_cidr'].split('/')[0]
(priv/'trusted_ips').write_bytes(f'127.0.0.1:\n{ip}:\n'.encode())
