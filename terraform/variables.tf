
# terraform/variables.tf

variable "project_name" {
  description = "Name of the project"
  type        = string
  default     = "project-devops-assignment"
}

variable "environment" {
  description = "Deployment environment"
  type        = string
  default     = "dev"
}

variable "aws_region" {
  description = "AWS region for deployment"
  type        = string
  default     = "ap-south-1"
}

variable "subnet_ids" {
  description = "Existing private subnet IDs for EKS"
  type        = list(string)
}

variable "kubernetes_version" {
  description = "Supported Kubernetes version"
  type        = string
  default     = "1.34"
}

variable "node_instance_types" {
  description = "EC2 instance types for EKS worker nodes"
  type        = list(string)
  default     = ["t3.medium"]
}

variable "desired_size" {
  description = "Desired worker node count"
  type        = number
  default     = 2
}

variable "min_size" {
  description = "Minimum worker node count"
  type        = number
  default     = 1
}

variable "max_size" {
  description = "Maximum worker node count"
  type        = number
  default     = 3
}
