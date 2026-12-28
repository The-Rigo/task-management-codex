from pydantic import BaseModel, ConfigDict, EmailStr, Field, StrictStr, field_validator


class Login(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    email: EmailStr
    password: StrictStr = Field(min_length=1)

    @field_validator("email")
    @classmethod
    def normalize(cls, value):
        return value.strip().lower()


class Register(Login):
    name: str = Field(min_length=1)
    password: StrictStr = Field(min_length=8)

    @field_validator("name", mode="before")
    @classmethod
    def clean(cls, value):
        return value.strip() if isinstance(value, str) else value
