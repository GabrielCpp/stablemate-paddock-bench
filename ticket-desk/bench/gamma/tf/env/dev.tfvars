environment = "dev"
namespace   = "ticket-desk-dev"
image_tag   = "dev"
oidc_issuer = "https://id.dev.example.com"
tls_enabled = false

apps = {
  "customer-ui" = {
    host     = "tickets.dev.example.com"
    replicas = 1
  }
  "it-portal" = {
    host     = "it.dev.example.com"
    replicas = 1
  }
}
