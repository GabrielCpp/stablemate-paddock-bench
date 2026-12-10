set -eu
export TF_DATA_DIR=/infra/.terraform
terraform apply -auto-approve -input=false -state=/state/terraform.tfstate -var "aws_endpoint=${AWS_ENDPOINT_URL}" -var "aws_region=${AWS_REGION}"
out() { terraform output -state=/state/terraform.tfstate -raw "$1"; }
if [ -n "${STABLEMATE_OUTPUTS:-}" ]; then
  {
    echo "EVENTS_QUEUE_URL=$(out queue_url)"
    echo "EVENTS_DEAD_LETTER_QUEUE_URL=$(out dead_letter_queue_url)"
    echo "EVENTS_TABLE=$(out table_name)"
    echo "EVENT_BUS_NAME=$(out bus_name)"
  } >> "$STABLEMATE_OUTPUTS"
fi
