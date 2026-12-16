# /src/infrastructure/config/app_config_models.py

from dataclasses import dataclass
from typing import Mapping

"""
@dataclass(frozen=True)
class SheetSpec:
    file_name: str | None
    worksheet_name: str
    worksheet_range: str


@dataclass(frozen=True)
class GoogleSheetsConfig:
    tables: Mapping[str, SheetSpec]


@dataclass(frozen=True)
class AppRuntimeConfig:
    google_sheets: GoogleSheetsConfig
"""
