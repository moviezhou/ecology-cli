"""
考勤模块 — 对标 lark-cli attendance

覆盖泛微 Ecology 考勤接口：打卡记录/统计/请假/加班/出差
"""

import click
from datetime import datetime, timedelta
from ..client import EcologyClient, format_output


@click.group()
def attendance():
    """考勤 — 打卡记录/统计/请假/加班/出差"""
    pass


# ── Shortcuts ───────────────────────────────────────────────

@attendance.command(name="+today")
@click.option("--user", "-u", help="用户 loginId（默认当前用户）")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def today_shortcut(user, format, dry_run):
    """快捷：今日打卡状态"""
    if dry_run:
        click.echo("GET /api/attendance/record/today")
        return

    client = EcologyClient()
    params = {}
    if user:
        params["userid"] = user
    result = client.get("/api/attendance/record/today", params)
    format_output(result, format)


@attendance.command(name="+week")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def week_shortcut(user, format, dry_run):
    """快捷：本周考勤记录"""
    if dry_run:
        click.echo("GET /api/attendance/record/list")
        return

    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    client = EcologyClient()
    params = {
        "startdate": monday.strftime("%Y-%m-%d"),
        "enddate": today.strftime("%Y-%m-%d"),
    }
    if user:
        params["userid"] = user
    result = client.get("/api/attendance/record/list", params)
    format_output(result, format,
                  columns=["date", "userid", "firstname", "firsttime", "lastname", "lasttime"])


@attendance.command(name="+month")
@click.option("--month", "-m", help="月份 (YYYY-MM)，默认当月")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def month_shortcut(month, user, format, dry_run):
    """快捷：月度考勤统计"""
    if dry_run:
        click.echo("GET /api/attendance/statistics")
        return

    if not month:
        month = datetime.now().strftime("%Y-%m")

    client = EcologyClient()
    params = {"month": month}
    if user:
        params["userid"] = user
    result = client.get("/api/attendance/statistics", params)
    format_output(result, format)


# ── API Commands ────────────────────────────────────────────

@attendance.group()
def record():
    """打卡记录 API"""
    pass


@record.command(name="list")
@click.option("--start-date", "-s", required=True, help="开始日期 YYYY-MM-DD")
@click.option("--end-date", "-e", required=True, help="结束日期 YYYY-MM-DD")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--page-size", "-n", default=50)
@click.option("--page-all", is_flag=True)
@click.option("--format", "-f", default="json")
def record_list(start_date, end_date, user, page_size, page_all, format):
    """查询打卡记录"""
    client = EcologyClient()
    params = {"startdate": start_date, "enddate": end_date, "pagesize": page_size}
    if user:
        params["userid"] = user
    result = client.paginate("/api/attendance/record/list", params=params,
                             page_all=page_all, method="GET")
    format_output(result, format,
                  columns=["date", "userid", "firstname", "firsttime", "lastname", "lasttime"])


@record.command(name="today")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--format", "-f", default="json")
def record_today(user, format):
    """今日打卡"""
    client = EcologyClient()
    params = {}
    if user:
        params["userid"] = user
    result = client.get("/api/attendance/record/today", params)
    format_output(result, format)


@attendance.command(name="statistics")
@click.option("--month", "-m", required=True, help="月份 YYYY-MM")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--format", "-f", default="json")
def statistics(month, user, format):
    """考勤统计"""
    client = EcologyClient()
    params = {"month": month}
    if user:
        params["userid"] = user
    result = client.get("/api/attendance/statistics", params)
    format_output(result, format)


@attendance.group()
def leave():
    """请假 API"""
    pass


@leave.command(name="list")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--start-date", "-s", help="开始日期")
@click.option("--end-date", "-e", help="结束日期")
@click.option("--format", "-f", default="json")
def leave_list(user, start_date, end_date, format):
    """请假记录"""
    client = EcologyClient()
    params = {}
    if user:
        params["userid"] = user
    if start_date:
        params["startdate"] = start_date
    if end_date:
        params["enddate"] = end_date
    result = client.get("/api/attendance/leave/list", params)
    format_output(result, format,
                  columns=["id", "userid", "leavetype", "startdate", "enddate", "days", "status"])


@leave.command(name="apply")
@click.option("--type", "leave_type", required=True, help="请假类型")
@click.option("--start", "-s", required=True, help="开始时间 YYYY-MM-DD HH:MM")
@click.option("--end", "-e", required=True, help="结束时间 YYYY-MM-DD HH:MM")
@click.option("--reason", "-r", required=True, help="请假事由")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def leave_apply(leave_type, start, end, reason, format, dry_run):
    """提交请假申请"""
    if dry_run:
        click.echo(f'POST /api/attendance/leave/apply')
        click.echo(f'  data: {{"leavetype":"{leave_type}","startdate":"{start}","enddate":"{end}","reason":"{reason}"}}')
        return
    client = EcologyClient()
    result = client.post("/api/attendance/leave/apply", {
        "leavetype": leave_type,
        "startdate": start,
        "enddate": end,
        "reason": reason,
    })
    format_output(result, format)


@attendance.group()
def overtime():
    """加班 API"""
    pass


@overtime.command(name="list")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--month", "-m", help="月份 YYYY-MM")
@click.option("--format", "-f", default="json")
def overtime_list(user, month, format):
    """加班记录"""
    client = EcologyClient()
    params = {}
    if user:
        params["userid"] = user
    if month:
        params["month"] = month
    result = client.get("/api/attendance/overtime/list", params)
    format_output(result, format,
                  columns=["id", "userid", "startdate", "enddate", "hours", "reason", "status"])


@overtime.command(name="apply")
@click.option("--start", "-s", required=True, help="开始时间")
@click.option("--end", "-e", required=True, help="结束时间")
@click.option("--reason", "-r", required=True, help="加班事由")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def overtime_apply(start, end, reason, format, dry_run):
    """提交加班申请"""
    if dry_run:
        click.echo(f'POST /api/attendance/overtime/apply')
        return
    client = EcologyClient()
    result = client.post("/api/attendance/overtime/apply", {
        "startdate": start, "enddate": end, "reason": reason,
    })
    format_output(result, format)


@attendance.group()
def trip():
    """出差 API"""
    pass


@trip.command(name="list")
@click.option("--user", "-u", help="用户 loginId")
@click.option("--format", "-f", default="json")
def trip_list(user, format):
    """出差记录"""
    client = EcologyClient()
    params = {}
    if user:
        params["userid"] = user
    result = client.get("/api/attendance/trip/list", params)
    format_output(result, format,
                  columns=["id", "userid", "destination", "startdate", "enddate", "days", "status"])
