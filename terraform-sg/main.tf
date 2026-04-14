terraform {
  required_providers {
    cloudru  = {
      source  = "cloud.ru/cloudru/cloud"
      version = ">= 1.3.2"
    }
  }
}

variable "CLOUDRU_KEY_ID" {
  type = string
  sensitive = true
}

variable "CLOUDRU_SECRET" {
  type = string
  sensitive = true
}

variable "CLOUDRU_PROJECT_ID" {
  type = string
}

variable "USER_NAME" {
  type = string
  sensitive = true
}

variable "USER_PASS" {
  type = string
  sensitive = true
}

variable "USER_PUBLIC_KEY" {
  type = string
}


variable "GIS_PROJECT_NAME" {
  # example: Gorod
  type = string
}

variable "CLUSTER_NUMBER" {
#  example: 1
  type = string
}

variable "CLUSTER_SUBNET" {
  # 10.0.
  type = string
}

variable "CLUSTER_GATEWAY" {
  type = string
}


#variable "CLUSTER_VIP" {
#  type = string
#}



variable "USERS_SUBNET" {
  type = string
}

variable "INFRA_SUBNET_GITLAB" {
  type = string
}

variable "INFRA_SUBNET_JUMPHOST" {
  type = string
}
# 3 вышестоящих подсети на должны быть одинаковыми, иначе создание группы безопасности упадет с ошибкой

provider "cloudru" {
  project_id = "${var.CLOUDRU_PROJECT_ID}"
  auth_key_id = "${var.CLOUDRU_KEY_ID}"
  auth_secret = "${var.CLOUDRU_SECRET}"
  iam_endpoint = "iam.api.cloud.ru:443"
  k8s_endpoint = "mk8s.api.cloud.ru:443"
  evolution_endpoint = "https://compute.api.cloud.ru"
  cloudplatform_endpoint = "organization.api.cloud.ru:443"
  dbaas_endpoint = "dbaas.api.cloud.ru:443"
}


resource "cloudru_evolution_security_group" "runner_security_group" {
  name = "sg-Infra-Gitlab-Runner-tf-corax"
  description = "Группа безопасности для связи с Gitlab Runner проекта Инфраструктурные сервисы ЕЦП tf"
  availability_zone {
    id = "7c99a597-8516-494f-a2c7-d7377048681e"
  }
  rules {
    direction = "egress"
    ether_type = "IPv4"
    ip_protocol = "any"
    port_range = "any"
    remote_ip_prefix = "0.0.0.0/0"
  }

  rules {
    direction = "ingress"
    ether_type = "IPv4"
    ip_protocol = "any"
    port_range = "any"
    remote_ip_prefix = "${var.INFRA_SUBNET_GITLAB}"
    description = "Правило для связи до Gltlab Runner"
  }
}