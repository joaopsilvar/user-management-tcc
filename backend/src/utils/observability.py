from aws_lambda_powertools import Logger, Tracer

logger = Logger(service="user-management-api")
tracer = Tracer(service="user-management-api")