"""Everything under /api/v1. Each service adds its own router here as it is built."""
from app.api.v1 import health
from app.services.auth.router import router as auth_router
from app.services.auth.users import router as users_router
from app.services.connector.router import router as connector_router
from app.services.outings.join import router as join_router
from app.services.outings.router import router as outings_router
from app.services.outings.state import router as outing_state_router
from app.services.outings.membership import router as membership_router
from app.services.outings.rounds import router as rounds_router
from app.services.plan.personal import router as personal_recommendations_router
from app.services.plan.router import router as plan_router
from app.services.preferences.account import router as account_preferences_router
from app.services.preferences.router import router as preferences_router
from app.services.restaurants.districts import router as districts_router
from app.services.restaurants.saved import router as saved_restaurants_router
from app.services.restaurants.router import router as restaurants_router
from app.services.voting.router import router as voting_router
from fastapi import APIRouter

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth_router)
api_router.include_router(users_router)
api_router.include_router(outings_router)
api_router.include_router(join_router)
api_router.include_router(outing_state_router)
api_router.include_router(membership_router)
api_router.include_router(rounds_router)
api_router.include_router(preferences_router)
api_router.include_router(account_preferences_router)
api_router.include_router(plan_router)
api_router.include_router(personal_recommendations_router)
api_router.include_router(restaurants_router)
api_router.include_router(districts_router)
api_router.include_router(saved_restaurants_router)
api_router.include_router(voting_router)
api_router.include_router(connector_router)
