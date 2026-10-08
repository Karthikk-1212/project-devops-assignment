module "ecs" {
  source = "../../modules/ecs"

  project_name = var.project_name
  environment  = var.environment
}
