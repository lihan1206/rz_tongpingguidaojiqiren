from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.core.security import hash_pwd
from app.models.alert import AlertRecord
from app.models.command import CommandTicket
from app.models.maintenance import MaintainOrder
from app.models.robot import RailRobot
from app.models.status_log import RobotPulse
from app.models.user import OpsUser


def seed_demo_data(db: Session) -> None:
    admin = db.query(OpsUser).filter(OpsUser.username == "admin").first()
    if admin is None:
        db.add(
            OpsUser(
                username="admin",
                display_name="系统管理员",
                password_hash=hash_pwd("123456"),
            )
        )
        db.flush()

    has_robot = db.query(RailRobot).first()
    if has_robot is not None:
        db.commit()
        return

    now = datetime.utcnow()
    robots = [
        RailRobot(
            robot_code="TC-RAIL-01",
            title="东线巡检一号",
            model_name="TC-RX8",
            route_name="东侧高位轨道",
            keeper="赵明达",
            battery_pct=78,
            speed_kmh=4.2,
            track_point="A1 -> A4",
            temperature_c=36.5,
            sensor_state="正常",
            health_note="驱动稳定，轨迹平顺",
            online_flag=True,
            last_heartbeat_at=now - timedelta(minutes=4),
        ),
        RailRobot(
            robot_code="TC-RAIL-02",
            title="北线运维二号",
            model_name="TC-MX5",
            route_name="北仓转运轨道",
            keeper="周启航",
            battery_pct=16,
            speed_kmh=1.6,
            track_point="B2 停靠位",
            temperature_c=47.8,
            sensor_state="正常",
            health_note="待补能，巡检频率已降低",
            online_flag=True,
            last_heartbeat_at=now - timedelta(minutes=7),
        ),
        RailRobot(
            robot_code="TC-RAIL-03",
            title="南线检修三号",
            model_name="TC-S9",
            route_name="南侧检修轨道",
            keeper="李景涛",
            battery_pct=54,
            speed_kmh=0,
            track_point="C3 故障隔离区",
            temperature_c=81.2,
            sensor_state="偏移告警",
            health_note="温度偏高，建议远程复位",
            online_flag=False,
            last_heartbeat_at=now - timedelta(minutes=28),
        ),
        RailRobot(
            robot_code="TC-RAIL-04",
            title="西线搬运四号",
            model_name="TC-LX3",
            route_name="西侧装配轨道",
            keeper="陈亦凡",
            battery_pct=92,
            speed_kmh=6.1,
            track_point="D1 -> D6",
            temperature_c=33.7,
            sensor_state="正常",
            health_note="运行良好",
            online_flag=True,
            last_heartbeat_at=now - timedelta(minutes=2),
        ),
    ]
    db.add_all(robots)
    db.flush()

    db.add_all(
        [
            RobotPulse(
                robot_id=robots[0].id,
                battery_pct=78,
                speed_kmh=4.2,
                track_point="A1 -> A4",
                temperature_c=36.5,
                sensor_state="正常",
                health_note="驱动稳定，轨迹平顺",
                online_flag="在线",
                reported_at=now - timedelta(minutes=4),
            ),
            RobotPulse(
                robot_id=robots[1].id,
                battery_pct=16,
                speed_kmh=1.6,
                track_point="B2 停靠位",
                temperature_c=47.8,
                sensor_state="正常",
                health_note="待补能，巡检频率已降低",
                online_flag="在线",
                reported_at=now - timedelta(minutes=7),
            ),
            RobotPulse(
                robot_id=robots[2].id,
                battery_pct=54,
                speed_kmh=0,
                track_point="C3 故障隔离区",
                temperature_c=81.2,
                sensor_state="偏移告警",
                health_note="温度偏高，建议远程复位",
                online_flag="离线",
                reported_at=now - timedelta(minutes=28),
            ),
            RobotPulse(
                robot_id=robots[3].id,
                battery_pct=92,
                speed_kmh=6.1,
                track_point="D1 -> D6",
                temperature_c=33.7,
                sensor_state="正常",
                health_note="运行良好",
                online_flag="在线",
                reported_at=now - timedelta(minutes=2),
            ),
        ]
    )

    db.add_all(
        [
            AlertRecord(
                robot_id=robots[1].id,
                alert_type="低电量",
                level_text="高",
                detail_text="北线运维二号电量低于 20%，请优先安排补能",
            ),
            AlertRecord(
                robot_id=robots[2].id,
                alert_type="温度异常",
                level_text="中",
                detail_text="南线检修三号设备温度已超过 80°C",
            ),
            AlertRecord(
                robot_id=robots[2].id,
                alert_type="离线告警",
                level_text="高",
                detail_text="南线检修三号最近 20 分钟未恢复在线",
            ),
        ]
    )

    db.add_all(
        [
            CommandTicket(
                robot_id=robots[2].id,
                command_name="远程复位",
                command_body="执行温控模组复位，保留诊断日志",
                send_status="已下发",
                sender="系统管理员",
                created_at=now - timedelta(minutes=18),
            ),
            CommandTicket(
                robot_id=robots[0].id,
                command_name="路径切换",
                command_body="切换至 A4 巡检支线，维持正常频率",
                send_status="已下发",
                sender="系统管理员",
                created_at=now - timedelta(hours=2),
            ),
        ]
    )

    db.add_all(
        [
            MaintainOrder(
                robot_id=robots[2].id,
                engineer_name="王修远",
                issue_text="温控模组波动，车体偏移传感器连续告警",
                solution_text="完成远程复位并安排现场检修校准",
                maintain_way="远程维护",
                created_at=now - timedelta(hours=3),
            ),
            MaintainOrder(
                robot_id=robots[1].id,
                engineer_name="刘柏川",
                issue_text="电池余量偏低，续航不足",
                solution_text="调整巡检路径并安排夜间补能",
                maintain_way="计划保养",
                created_at=now - timedelta(hours=10),
            ),
        ]
    )

    db.commit()

