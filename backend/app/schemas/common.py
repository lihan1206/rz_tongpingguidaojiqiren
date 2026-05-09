from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class LoginPayload(BaseModel):
    username: str = Field(min_length=3, max_length=32)
    password: str = Field(min_length=6, max_length=32)


class LoginResult(BaseModel):
    token: str
    username: str
    display_name: str


class RobotBase(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    robot_code: str = Field(min_length=2, max_length=40)
    model_name: str = Field(min_length=2, max_length=100)
    route_name: str = Field(min_length=2, max_length=120)
    keeper: str = Field(min_length=2, max_length=60)


class RobotCreate(RobotBase):
    pass


class RobotUpdate(RobotBase):
    pass


class RobotHeartbeat(BaseModel):
    battery_pct: int = Field(ge=0, le=100)
    speed_kmh: float = Field(ge=0, le=120)
    track_point: str = Field(min_length=1, max_length=80)
    temperature_c: float = Field(ge=-20, le=150)
    sensor_state: str = Field(min_length=1, max_length=60)
    health_note: str = Field(min_length=2, max_length=300)
    online_flag: bool


class RobotRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    robot_code: str
    model_name: str
    route_name: str
    keeper: str
    online_flag: bool
    battery_pct: int
    speed_kmh: float
    track_point: str
    temperature_c: float
    sensor_state: str
    health_note: str
    last_heartbeat_at: datetime
    created_at: datetime


class AlertRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    robot_id: int
    alert_type: str
    level_text: str
    detail_text: str
    deal_state: str
    handler_name: str | None
    created_at: datetime
    finished_at: datetime | None


class AlertClosePayload(BaseModel):
    handler_name: str = Field(min_length=2, max_length=60)


class CommandCreate(BaseModel):
    robot_id: int
    command_name: str = Field(min_length=2, max_length=50)
    command_body: str = Field(min_length=2, max_length=300)
    sender: str = Field(min_length=2, max_length=60)


class CommandRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    robot_id: int
    command_name: str
    command_body: str
    send_status: str
    sender: str
    created_at: datetime


class MaintainCreate(BaseModel):
    robot_id: int
    engineer_name: str = Field(min_length=2, max_length=60)
    issue_text: str = Field(min_length=2, max_length=300)
    solution_text: str = Field(min_length=2, max_length=300)
    maintain_way: str = Field(min_length=2, max_length=30)


class MaintainUpdate(MaintainCreate):
    pass


class MaintainRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    robot_id: int
    engineer_name: str
    issue_text: str
    solution_text: str
    maintain_way: str
    created_at: datetime


class OverviewData(BaseModel):
    total_robots: int
    online_robots: int
    open_alerts: int
    today_commands: int
    avg_battery: int
    latest_alerts: list[dict]
    robots: list[dict]

