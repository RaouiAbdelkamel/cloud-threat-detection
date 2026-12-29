output "vm_public_ips" {
  value = { for k, v in aws_instance.vm : k => v.public_ip }
}
output "instance_ids" {
  value = { for k, v in aws_instance.vm : k => v.id }
}
output "logs_bucket" {
  value = aws_s3_bucket.logs.id
}
output "data_bucket" {
  value = aws_s3_bucket.data.id
}
output "cloudtrail_name" {
  value = aws_cloudtrail.main.name
}
output "public_subnet_id" {
  value = aws_subnet.public.id
}
output "flow_log" {
  value = aws_flow_log.vpc.id
}
