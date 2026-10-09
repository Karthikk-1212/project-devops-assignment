
module "eks" {
  source = "./modules/eks"

  project_name        = var.project_name
  environment         = var.environment
  aws_region          = var.aws_region
  subnet_ids          = var.subnet_ids
  kubernetes_version  = var.kubernetes_version
  node_instance_types = var.node_instance_types

  desired_size = var.desired_size
  min_size     = var.min_size
  max_size     = var.max_size
}
