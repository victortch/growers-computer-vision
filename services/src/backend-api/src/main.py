"""Entrypoint of the service."""

import logging

from export.router import EXPORT_ROUTER
from fastapi.middleware import Middleware
from middleware.auth_middleware import AuthMiddleware
from sample.routes import IMAGE_ROUTER, SAMPLE_ROUTER
from smartlab_service import SmartLabService
from stats.routes import STATS_ROUTER
from user_sso.routes import AUTH_ROUTER
from recipe.routes import RECIPE_ROUTER

LOGGER = logging.getLogger(__name__)

APP_ROUTERS = {
    "sample": SAMPLE_ROUTER,
    "dashboard": STATS_ROUTER,
    "export": EXPORT_ROUTER,
    "image": IMAGE_ROUTER,
    "microsoft": AUTH_ROUTER,
    "recipes": RECIPE_ROUTER
}
if __name__ == "__main__":
    middleware_list = [Middleware(AuthMiddleware)]
    smartlab_service = SmartLabService(title="smartlab-backend", host="0.0.0.0", middleware=middleware_list)  # noqa: S104 Binding to all since in Kubernetes
    smartlab_service.register_routers(APP_ROUTERS)
    smartlab_service.start()
