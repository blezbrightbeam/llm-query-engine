 terraform {
   backend "s3" {
     bucket = "zuto-terraform-state-files"
     key    = "lambda/{{lambda-python-template.project-name}}/{{lambda-python-template.project-name}}.tfstate"
     region = "eu-west-2"
     acl    = "bucket-owner-full-control"
   }
 }
