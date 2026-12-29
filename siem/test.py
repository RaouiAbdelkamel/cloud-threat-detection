"""Teste les règles sur des lignes JSON en mémoire avec le moteur Wazuh local."""
from pathlib import Path
import json, re, subprocess, sys
base=Path(__file__).resolve().parent
cases={'CreateAccessKey':100105,'CreateUser':100106,'StopLogging':100108,
       'DeleteFlowLogs':100109,'PutBucketPolicy':100110,'AttachRolePolicy':100107,
       'GetObject':100191,'DescribeInstances':100100,'Falco':100117}
events=[]
for name in cases:
    d=json.loads((base/'tests/sample_createaccesskey.json').read_text())
    d['aws']['eventName']=name
    if name=='Falco':
        d={'rule':'Terminal shell in container','priority':'Notice','source':'syscall'}
    events.append(d)
proc=subprocess.run(['docker','exec','-i','cloudsoc-wazuh.manager-1','/var/ossec/bin/wazuh-logtest'],
                    input=''.join(json.dumps(e)+'\n' for e in events),text=True,capture_output=True,check=True)
found=re.findall(r"\bid: '(\d+)'",proc.stdout+proc.stderr)
if len(found)!=len(cases):
    print((proc.stdout+proc.stderr)[-500:])
    raise SystemExit(f'Nombre de résultats incorrect : {found}')
for (name,expected),actual in zip(cases.items(),found):
    print(name,expected,actual,'OK' if expected==int(actual) else 'ECHEC')
if int(found[0])==100105:
    fake={'agent':{'name':'TEST-LOCAL'},'rule':{'id':found[0],'level':10,'groups':['cloud_lab']}}
    subprocess.run([sys.executable,str(base.parent/'soar'/'triage.py')],input=json.dumps(fake)+'\n',text=True,check=True)
if list(map(int,found))!=list(cases.values()):
    raise SystemExit(1)
