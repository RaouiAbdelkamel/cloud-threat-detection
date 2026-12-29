#!/bin/bash
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
apt-get install -y --no-install-recommends python3-venv
python3 -m venv --system-site-packages /opt/cloudsoc-python
/opt/cloudsoc-python/bin/python -m pip install --only-binary=:all: 'pyarrow>=19,<22' 'numpy<2.3' 'boto3>=1.34,<2' 'requests<3' 'packaging' 'python-dateutil'
/opt/cloudsoc-python/bin/python -c 'import pyarrow,boto3;print(pyarrow.__version__,boto3.__version__)'
mkdir -p /etc/systemd/system/wazuh-agent.service.d
cat >/etc/systemd/system/wazuh-agent.service.d/cloudsoc.conf <<'CONF'
[Service]
Environment="PATH=/opt/cloudsoc-python/bin:/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
Environment="PYTHONPATH=/opt/cloudsoc-python/lib/python3.10/site-packages"
CONF
mkdir -p /var/log/falco
touch /var/log/falco/events.json
sed -i 's|<queue_size>5000</queue_size>|<queue_size>25000</queue_size>|' /var/ossec/etc/ossec.conf
systemctl daemon-reload
systemctl restart wazuh-agent
systemctl is-active wazuh-agent
