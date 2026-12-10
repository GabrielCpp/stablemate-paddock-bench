locals {
  labels = {
    "app.kubernetes.io/part-of"    = "ticket-desk"
    "app.kubernetes.io/managed-by" = "terraform"
    "ticket-desk/environment"      = var.environment
  }
}

resource "kubernetes_namespace" "web" {
  metadata {
    name   = var.namespace
    labels = local.labels
  }
}

resource "helm_release" "web" {
  for_each = var.apps

  name      = each.key
  namespace = kubernetes_namespace.web.metadata[0].name
  chart     = "${path.module}/../charts/web"

  atomic          = true
  cleanup_on_fail = true
  wait            = true
  timeout         = 300

  set_sensitive {
    name  = "secrets.oidcClientSecret"
    value = var.oidc_client_secret
  }

  set_sensitive {
    name  = "secrets.sessionSecret"
    value = var.session_secret
  }

  values = [
    yamlencode({
      app          = each.key
      replicaCount = each.value.replicas
      image = {
        repository = "${var.image_registry}/${each.key}"
        tag        = var.image_tag
      }
      config = {
        publicUrl    = "${var.tls_enabled ? "https" : "http"}://${each.value.host}"
        oidcIssuer   = var.oidc_issuer
        oidcClientId = var.oidc_client_id
        grpc         = var.grpc_addrs
      }
      ingress = {
        enabled   = true
        className = var.ingress_class_name
        host      = each.value.host
        tls = {
          enabled    = var.tls_enabled
          secretName = "${each.key}-tls"
        }
      }
    })
  ]
}
