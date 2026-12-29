resource "aws_iam_role" "reader" {
  name = "${var.project}-reader-${local.suffix}"
  assume_role_policy = jsonencode({
    Version   = "2012-10-17"
    Statement = [{ Effect = "Allow", Principal = { Service = "ec2.amazonaws.com" }, Action = "sts:AssumeRole" }]
  })
}
resource "aws_iam_role_policy" "reader" {
  name = "wazuh-log-reader"
  role = aws_iam_role.reader.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = "ec2:DescribeFlowLogs", Resource = "*", Condition = { StringEquals = { "aws:RequestedRegion" = var.region } } },
      { Effect = "Allow", Action = ["s3:ListBucket", "s3:GetBucketLocation"], Resource = aws_s3_bucket.logs.arn },
      { Effect = "Allow", Action = "s3:GetObject", Resource = ["${aws_s3_bucket.logs.arn}/AWSLogs/${local.account_id}/CloudTrail/*", "${aws_s3_bucket.logs.arn}/vpcflowlogs/AWSLogs/${local.account_id}/vpcflowlogs/*"] }
    ]
  })
}
resource "aws_iam_instance_profile" "reader" {
  name = aws_iam_role.reader.name
  role = aws_iam_role.reader.name
}
