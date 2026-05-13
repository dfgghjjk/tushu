from pydantic import BaseModel


class SettingItem(BaseModel):
    config_key: str
    config_value: str
    description: str | None = None


class SettingUpdate(BaseModel):
    config_value: str
