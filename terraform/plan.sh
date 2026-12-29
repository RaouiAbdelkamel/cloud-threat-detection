#!/bin/bash
set -eu -o pipefail
cd "$(dirname "$0")"
export AWS_REGION=eu-west-3 AWS_DEFAULT_REGION=eu-west-3 AWS_PAGER=""
test "$(uname -m)" = x86_64
if [ ! -e terraform.tfstate ]; then
  aws cloudtrail describe-trails --query "trailList[].Name" --output json
  aws ec2 describe-instances --filters Name=tag:Project,Values=cloudsoc --query "Reservations[].Instances[].State.Name" --output json
fi
if [ ! -x ./terraform ]; then
  curl --retry 2 -fsSLo tf.zip https://releases.hashicorp.com/terraform/1.14.4/terraform_1.14.4_linux_amd64.zip
  echo '4a24b18865d9419ba7882567cb7429dd1525b3e2029a9e38f612d476ba8c3dea  tf.zip' | sha256sum -c
  unzip -oq tf.zip terraform
fi
mkdir -p .terraform
if ! ./terraform init -input=false -no-color >init.log 2>&1; then tail -18 init.log; exit 1; fi
if ! ./terraform plan -no-color -input=false -out=lab.tfplan >plan.log 2>&1; then tail -20 plan.log; exit 1; fi
grep -E 'Plan:|Warning|No changes' plan.log || true
./terraform show -json lab.tfplan | python3 -c 'import json,sys; d=json.load(sys.stdin);print(", ".join(r["address"] for r in d["resource_changes"] if "create" in r["change"]["actions"])); assert all(set(r["change"]["actions"])<=set(["create","read","no-op"]) for r in d["resource_changes"])'
echo PLAN_OK
