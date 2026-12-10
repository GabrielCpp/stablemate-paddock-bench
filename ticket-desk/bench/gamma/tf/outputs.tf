output "namespace" {
  description = "Namespace the apps are installed into."
  value       = kubernetes_namespace.web.metadata[0].name
}

output "hosts" {
  description = "Public host of each app."
  value       = { for name, app in var.apps : name => app.host }
}
