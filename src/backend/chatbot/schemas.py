"""인증, 관리자, 채팅 API의 요청 데이터 형식을 정의한다."""

import uuid

from pydantic import BaseModel, ConfigDict, Field, StrictBool, StrictInt


class Credentials(BaseModel):
    # 로그인용 이름과 비밀번호의 입력 형식.
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class AdminClaim(BaseModel):
    # 최초 관리자 등록에 필요한 설정 코드 입력 형식.
    model_config = ConfigDict(extra="forbid")
    setup_token: str = Field(min_length=1, max_length=512)


class Approval(BaseModel):
    # AI 이용 허용 여부를 받는 입력 형식.
    model_config = ConfigDict(extra="forbid")
    allowed: StrictBool


class Limit(BaseModel):
    # 관리자가 설정하는 AI 호출 상한 입력 형식.
    model_config = ConfigDict(extra="forbid")
    cap: StrictInt = Field(ge=0, le=100)


class Question(BaseModel):
    # 질문 및 선택적 매장·공유·중복 방지 식별자 입력 형식.
    model_config = ConfigDict(extra="forbid")
    question: str = Field(min_length=1, max_length=2000)
    submission_id: uuid.UUID | None = None
    store_id: StrictInt | None = Field(
        default=None, gt=0, le=9223372036854775807
    )
    share_with_store: StrictBool = False
