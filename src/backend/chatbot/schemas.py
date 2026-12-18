"""Request schemas used by authentication, administration, and chat."""

import uuid

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class AdminClaim(BaseModel):
    model_config = ConfigDict(extra="forbid")
    setup_token: str = Field(min_length=1, max_length=512)


class Approval(BaseModel):
    model_config = ConfigDict(extra="forbid")
    allowed: StrictBool


class Limit(BaseModel):
    model_config = ConfigDict(extra="forbid")
    cap: StrictInt = Field(ge=0, le=100)


class Question(BaseModel):
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    submission_id: uuid.UUID | None = None
    store_id: StrictInt | None = Field(default=None, gt=0, le=9223372036854775807)
    share_with_store: StrictBool = False
