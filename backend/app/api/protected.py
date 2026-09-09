from fastapi import APIRouter
from fastapi import Depends

from app.auth.dependencies import (
    get_current_user,
    require_admin,
    require_farmer
)

from app.models.user import User


router = APIRouter()


@router.get("/me")
def get_me(
    current_user: User = Depends(get_current_user)
):

    return {
        "id": current_user.id,
        "username": current_user.username,
        "role": current_user.role
    }


@router.get("/admin-only")
def admin_only(
    current_user: User = Depends(require_admin)
):

    return {
        "message": "Welcome Admin",
        "user": current_user.username
    }


@router.get("/farmer-only")
def farmer_only(
    current_user: User = Depends(require_farmer)
):

    return {
        "message": "Farmer Access Granted",
        "user": current_user.username
    }