from aws_lambda_powertools.event_handler import ApiGatewayResolver
from aws_lambda_powertools.logging import correlation_paths
from aws_lambda_powertools.utilities.typing import LambdaContext

from src.controllers import home, tasks, users
from src.core import settings
from src.db import init_database
from src.utils.async_adapter import run_async
from src.utils.observability import logger


def create_app() -> ApiGatewayResolver:
    app = ApiGatewayResolver(enable_validation=True)

    app.enable_swagger("/swagger")
    app.configure_openapi(
        title="User Management API",
        version=settings.app_version,
        description="CRUD de users e tasks com MongoDB (Beanie) usando AWS Lambda Powertools.",
    )

    app.include_router(home.router, prefix=settings.api_prefix)
    app.include_router(users.router, prefix=settings.api_prefix)
    app.include_router(tasks.router, prefix=settings.api_prefix)

    return app


app = create_app()


@logger.inject_lambda_context(correlation_id_path=correlation_paths.API_GATEWAY_REST)
def lambda_handler(event: dict, context: LambdaContext):
    run_async(init_database())
    return app.resolve(event, context)
