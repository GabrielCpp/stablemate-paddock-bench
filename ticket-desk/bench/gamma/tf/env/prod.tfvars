environment = "prod"
namespace   = "ticket-desk"
image_tag   = "1.0.0"
oidc_issuer = "https://id.example.com"
tls_enabled = true

apps = {
  "customer-ui" = {
    host     = "tickets.example.com"
    replicas = 3
  }
  "it-portal" = {
    host     = "it.example.com"
    replicas = 2
  }
}
