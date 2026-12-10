variable "environment" {
  description = "Environment name, used in the namespace and the labels."
  type        = string
}

variable "kubeconfig_path" {
  description = "Path to the kubeconfig of the target cluster."
  type        = string
  default     = "~/.kube/config"
}

variable "kube_context" {
  description = "Kubeconfig context of the target cluster. Null uses the current context."
  type        = string
  default     = null
}

variable "namespace" {
  description = "Namespace the web apps are installed into."
  type        = string
}

variable "image_registry" {
  description = "Registry and path prefix the app images are pushed to."
  type        = string
  default     = "example.com/gamma"
}

variable "image_tag" {
  description = "Tag of the app images to deploy."
  type        = string
}

variable "ingress_class_name" {
  description = "Ingress class served by the cluster's ingress controller."
  type        = string
  default     = "nginx"
}

variable "tls_enabled" {
  description = "Terminate TLS on the ingress with the per-app secret."
  type        = bool
  default     = false
}

variable "oidc_issuer" {
  description = "Issuer URL of the company identity provider."
  type        = string
}

variable "oidc_client_id" {
  description = "OAuth client id of the web apps."
  type        = string
  default     = "ticket-desk-web"
}

variable "oidc_client_secret" {
  description = "OAuth client secret of the web apps."
  type        = string
  sensitive   = true
}

variable "session_secret" {
  description = "Key that signs the session cookie. At least 32 characters."
  type        = string
  sensitive   = true
}

variable "grpc_addrs" {
  description = "Address of each backend gRPC service, keyed by service name."
  type        = map(string)
  default = {
    ticket        = "ticket.zeta.svc.cluster.local:50051"
    user          = "user.zeta.svc.cluster.local:50052"
    notifications = "notifications.zeta.svc.cluster.local:50053"
    asset         = "asset.zeta.svc.cluster.local:50054"
    sla           = "sla.zeta.svc.cluster.local:50055"
    knowledge     = "knowledge.zeta.svc.cluster.local:50056"
    attachment    = "attachment.zeta.svc.cluster.local:50057"
    audit         = "audit.zeta.svc.cluster.local:50058"
    reporting     = "reporting.zeta.svc.cluster.local:50059"
  }
}

variable "apps" {
  description = "The web apps to install, keyed by app name. Each key is a directory under apps/."
  type = map(object({
    host     = string
    replicas = number
  }))
}
