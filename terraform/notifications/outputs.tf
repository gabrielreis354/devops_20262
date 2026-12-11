output "instance_public_ip" {
  description = "IP publico da instancia"
  value       = aws_instance.notifications.public_ip
}

output "instance_id" {
  description = "ID da instancia"
  value       = aws_instance.notifications.id
}

output "service_url" {
  description = "URL do servico"
  value       = "http://${aws_instance.notifications.public_ip}:3001"
}

output "health_check_url" {
  description = "URL do health check"
  value       = "http://${aws_instance.notifications.public_ip}:3001/health"
}
