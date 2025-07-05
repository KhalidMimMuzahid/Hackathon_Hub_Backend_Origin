
from typing import cast
from app.common.types import TAuth
from fastapi import Request


def get_auth(request: Request) -> TAuth:
    return cast(TAuth, request.state.user)
