terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = "ap-southeast-2"
}

import {
  to = aws_instance.myapp_server
  id = "i-01a6350822867f46b"
}

import {
  to = aws_security_group.myapp_sg
  id = "sg-05d67cde55ebfd1b1"
}
