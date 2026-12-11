variable "aws_region" {
  description = "Regiao AWS (Learner Lab: us-east-1)"
  default     = "us-east-1"
}

variable "ami_id" {
  description = "AMI do Amazon Linux 2023"
  type        = string
}

variable "key_name" {
  description = "Nome da key pair SSH"
  type        = string
}

variable "docker_image" {
  description = "Imagem Docker do servico (ECR)"
  type        = string
}

variable "environment" {
  description = "Ambiente (staging/production)"
  default     = "staging"
}

variable "allowed_ssh_cidr" {
  description = "CIDR permitido para SSH (restrinja ao seu IP /32)"
  default     = "0.0.0.0/0"
}

variable "instance_type" {
  description = "Tipo da instancia (t3.micro e elegivel ao free tier nesta conta; t2.micro nao)"
  default     = "t3.micro"
}
