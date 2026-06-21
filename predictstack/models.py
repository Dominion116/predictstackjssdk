"""Pydantic models mirroring the PredictStack backend response shapes.

All monetary amounts are in microstacks (1 STX = 1_000_000 microstacks).
outcome=True means YES, outcome=False means NO.
"""
from __future__ import annotations

from pydantic import BaseModel, ConfigDict


class _CamelModel(BaseModel):
    """Base for all API response models.

    Accepts both camelCase (API wire format) and snake_case field names so
    callers can do ``Market(yes_pool_micro=...)`` or ``Market(**api_dict)``.
    """

    model_config = ConfigDict(populate_by_name=True, extra="ignore")
