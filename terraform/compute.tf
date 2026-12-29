data "aws_ami" "ubuntu" {
  most_recent = true
  owners      = ["099720109477"]
  filter {
    name   = "name"
    values = ["ubuntu/images/hvm-ssd/ubuntu-jammy-22.04-amd64-server-*"]
  }
  filter {
    name   = "state"
    values = ["available"]
  }
}
resource "aws_key_pair" "lab" {
  key_name   = "${var.project}-key-${local.suffix}"
  public_key = var.ssh_public_key
}
resource "aws_instance" "vm" {
  lifecycle {
    ignore_changes = [ami]
  }
  for_each               = toset(["web", "app"])
  depends_on             = [aws_route_table_association.public, aws_iam_role_policy.reader]
  ami                    = data.aws_ami.ubuntu.id
  instance_type          = "t3.micro"
  subnet_id              = aws_subnet.public.id
  vpc_security_group_ids = [aws_security_group.lab.id]
  key_name               = aws_key_pair.lab.key_name
  iam_instance_profile   = each.key == "app" ? aws_iam_instance_profile.reader.name : null
  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }
  credit_specification {
    cpu_credits = "standard"
  }
  root_block_device {
    volume_size           = 12
    volume_type           = "gp3"
    encrypted             = true
    delete_on_termination = true
  }
  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    hostname = "${var.project}-${each.key}"
    app      = each.key == "app"
    bucket   = aws_s3_bucket.logs.id
    region   = var.region
  })
  tags = { Name = "${var.project}-${each.key}" }
}