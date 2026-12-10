output "network_name" {
  description = "Terraform-managed Docker network used by the web service."
  value       = docker_network.application.name
}

output "volume_name" {
  description = "Terraform-managed persistent SQLite volume."
  value       = docker_volume.database.name
}

output "application_url" {
  description = "Browser URL to use AFTER the Docker Compose deployment succeeds."
  value       = "http://localhost:${var.host_port}"
}

output "ansible_vars" {
  description = "Export with terraform output -json ansible_vars and pass to Ansible with -e @file."
  value = {
    docker_network_name = docker_network.application.name
    sqlite_volume_name  = docker_volume.database.name
    host_port           = var.host_port
  }
}
