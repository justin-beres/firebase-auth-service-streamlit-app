# src/interface_adapters/controllers/auth_controller.py

from src.auth_firebase.application.app_auth_use_case.fb_auth_dtos import (
    LoginRequestDTO
)
from src.auth_firebase.application.app_auth_use_case.login_user_use_case import (
    LoginUser
)


class AuthController:
    def __init__(self,
                 login_user: LoginUser):
        self._login_user = login_user

    def login(self, email: str, password: str):
        request = LoginRequestDTO(
            email=email,
            password=password
        )
        return self._login_user.execute(request)
