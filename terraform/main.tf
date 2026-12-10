terraform {
  required_version = ">= 1.6.0, < 2.0.0"

  required_providers {
    docker = {
      source  = "kreuzwerker/docker"
      version = "3.6.2"
    }
  }
}

provider "docker" {
  host = var.docker_host
}

# Resource 1: the application joins an explicitly managed Docker bridge.
resource "docker_network" "application" {
  name   = var.docker_network_name
  driver = "bridge"

  labels {
    label = "project"
    value = "student-management-devops"
  }

  labels {
    label = "managed-by"
    value = "terraform"
  }
}

# Resource 2: SQLite data survives application container replacement.
resource "docker_volume" "database" {
  name = var.sqlite_volume_name

  labels {
    label = "project"
    value = "student-management-devops"
  }

  labels {
    label = "managed-by"
    value = "terraform"
  }
}
