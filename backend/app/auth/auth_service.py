from app.models.user import User

from app.auth.security import (
    verify_password,
    create_access_token
)


def authenticate_user(
    db,
    username,
    password
):

    user = db.query(User).filter(
        User.username == username
    ).first()

    if not user:
        return None

    if not verify_password(
        password,
        user.password_hash
    ):
        return None

    return user


def login_user(
    db,
    username,
    password
):

    user = authenticate_user(
        db,
        username,
        password
    )

    if not user:
        return None

    token = create_access_token({
        "sub": user.username,
        "role": user.role,
        "user_id": user.id
    })

    return {
        "access_token": token,
        "token_type": "bearer"
    }