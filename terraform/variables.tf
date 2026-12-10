variable "docker_host" {
  description = "Local Docker daemon socket. WSL2 Docker Desktop integration uses this path."
  type        = string
  default     = "unix:///var/run/docker.sock"
}

variable "docker_network_name" {
  description = "Name of the bridge network consumed by Docker Compose."
  type        = string
  default     = "student-mgmt-network"

  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_.-]*$", var.docker_network_name))
    error_message = "Use letters, digits, underscores, dots or hyphens; start with a letter or digit."
  }
}

variable "sqlite_volume_name" {
  description = "Persistent Docker volume containing /data/students.db."
  type        = string
  default     = "student-mgmt-data"

  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_.-]*$", var.sqlite_volume_name))
    error_message = "Use letters, digits, underscores, dots or hyphens; start with a letter or digit."
  }
}

variable "host_port" {
  description = "Local browser port passed to Ansible and Compose. Terraform does not publish it."
  type        = number
  default     = 5000

  validation {
    condition     = var.host_port >= 1024 && var.host_port <= 65535 && floor(var.host_port) == var.host_port
    error_message = "host_port must be an integer between 1024 and 65535."
  }
}
