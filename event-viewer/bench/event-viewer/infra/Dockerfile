FROM hashicorp/terraform:1.12
WORKDIR /infra
COPY *.tf ./
RUN terraform init -input=false
COPY apply.sh /apply.sh
ENTRYPOINT ["/bin/sh", "/apply.sh"]
