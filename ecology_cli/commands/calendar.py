"""
日程会议模块 — 对标 lark-cli calendar + vc

覆盖泛微 Ecology 日程/会议室接口
"""

import click
from datetime import datetime, timedelta
from ..client import EcologyClient, format_output


@click.group()
def calendar():
    """日程会议 — 日程管理/会议室预定"""
    pass


# ── Shortcuts ───────────────────────────────────────────────

@calendar.command(name="+today")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def today_shortcut(format, dry_run):
    """快捷：今日日程"""
    if dry_run:
        click.echo("GET /api/calendar/list")
        return
    today = datetime.now().strftime("%Y-%m-%d")
    client = EcologyClient()
    result = client.get("/api/calendar/list", {
        "startdate": today, "enddate": today,
    })
    format_output(result, format,
                  columns=["id", "title", "starttime", "endtime", "location"])


@calendar.command(name="+week")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def week_shortcut(format, dry_run):
    """快捷：本周日程"""
    if dry_run:
        click.echo("GET /api/calendar/list")
        return
    today = datetime.now()
    monday = today - timedelta(days=today.weekday())
    sunday = monday + timedelta(days=6)
    client = EcologyClient()
    result = client.get("/api/calendar/list", {
        "startdate": monday.strftime("%Y-%m-%d"),
        "enddate": sunday.strftime("%Y-%m-%d"),
    })
    format_output(result, format,
                  columns=["id", "title", "startdate", "enddate", "location"])


@calendar.command(name="+create")
@click.option("--title", "-t", required=True, help="日程标题")
@click.option("--start", "-s", required=True, help="开始时间 YYYY-MM-DD HH:MM")
@click.option("--end", "-e", required=True, help="结束时间 YYYY-MM-DD HH:MM")
@click.option("--location", "-l", help="地点")
@click.option("--reminder", "-r", type=int, help="提前提醒分钟数")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def create_shortcut(title, start, end, location, reminder, format, dry_run):
    """快捷：创建日程"""
    if dry_run:
        click.echo(f'POST /api/calendar/create')
        click.echo(f'  data: {{"title":"{title}","starttime":"{start}","endtime":"{end}"}}')
        return
    client = EcologyClient()
    data = {"title": title, "starttime": start, "endtime": end}
    if location:
        data["location"] = location
    if reminder is not None:
        data["reminder"] = reminder
    result = client.post("/api/calendar/create", data)
    format_output(result, format)


# ── API Commands ────────────────────────────────────────────

@calendar.group()
def event():
    """日程 API"""
    pass


@event.command(name="list")
@click.option("--start-date", "-s", required=True, help="开始日期 YYYY-MM-DD")
@click.option("--end-date", "-e", required=True, help="结束日期 YYYY-MM-DD")
@click.option("--format", "-f", default="json")
def event_list(start_date, end_date, format):
    """日程列表"""
    client = EcologyClient()
    result = client.get("/api/calendar/list", {
        "startdate": start_date, "enddate": end_date,
    })
    format_output(result, format,
                  columns=["id", "title", "starttime", "endtime", "location"])


@event.command(name="create")
@click.option("--title", "-t", required=True, help="标题")
@click.option("--start", "-s", required=True, help="开始时间")
@click.option("--end", "-e", required=True, help="结束时间")
@click.option("--location", "-l", help="地点")
@click.option("--description", "-d", help="描述")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def event_create(title, start, end, location, description, format, dry_run):
    """创建日程"""
    if dry_run:
        click.echo(f'POST /api/calendar/create')
        return
    client = EcologyClient()
    data = {"title": title, "starttime": start, "endtime": end}
    if location:
        data["location"] = location
    if description:
        data["description"] = description
    result = client.post("/api/calendar/create", data)
    format_output(result, format)


@event.command(name="update")
@click.option("--id", "event_id", required=True, help="日程 ID")
@click.option("--title", "-t", help="标题")
@click.option("--start", "-s", help="开始时间")
@click.option("--end", "-e", help="结束时间")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def event_update(event_id, title, start, end, format, dry_run):
    """更新日程"""
    if dry_run:
        click.echo(f'POST /api/calendar/update')
        return
    client = EcologyClient()
    data = {"id": event_id}
    if title:
        data["title"] = title
    if start:
        data["starttime"] = start
    if end:
        data["endtime"] = end
    result = client.post("/api/calendar/update", data)
    format_output(result, format)


@event.command(name="delete")
@click.option("--id", "event_id", required=True, help="日程 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def event_delete(event_id, format, dry_run):
    """删除日程"""
    if dry_run:
        click.echo(f'POST /api/calendar/delete {{"id":"{event_id}"}}')
        return
    client = EcologyClient()
    result = client.post("/api/calendar/delete", {"id": event_id})
    format_output(result, format)


@calendar.group()
def room():
    """会议室 API"""
    pass


@room.command(name="query")
@click.option("--date", "-d", required=True, help="日期 YYYY-MM-DD")
@click.option("--start", "-s", help="开始时间 HH:MM")
@click.option("--end", "-e", help="结束时间 HH:MM")
@click.option("--capacity", "-c", type=int, help="容纳人数")
@click.option("--format", "-f", default="json")
def room_query(date, start, end, capacity, format):
    """查询可用会议室"""
    client = EcologyClient()
    params = {"date": date}
    if start:
        params["starttime"] = start
    if end:
        params["endtime"] = end
    if capacity:
        params["capacity"] = capacity
    result = client.get("/api/meetingroom/query", params)
    format_output(result, format,
                  columns=["id", "name", "location", "capacity", "status"])


@room.command(name="book")
@click.option("--room-id", "-r", required=True, help="会议室 ID")
@click.option("--date", "-d", required=True, help="日期 YYYY-MM-DD")
@click.option("--start", "-s", required=True, help="开始时间 HH:MM")
@click.option("--end", "-e", required=True, help="结束时间 HH:MM")
@click.option("--topic", "-t", required=True, help="会议主题")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def room_book(room_id, date, start, end, topic, format, dry_run):
    """预定会议室"""
    if dry_run:
        click.echo(f'POST /api/meetingroom/book')
        return
    client = EcologyClient()
    result = client.post("/api/meetingroom/book", {
        "roomid": room_id, "date": date,
        "starttime": start, "endtime": end,
        "topic": topic,
    })
    format_output(result, format)


@room.command(name="cancel")
@click.option("--id", "booking_id", required=True, help="预定 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def room_cancel(booking_id, format, dry_run):
    """取消预定"""
    if dry_run:
        click.echo(f'POST /api/meetingroom/cancel {{"id":"{booking_id}"}}')
        return
    client = EcologyClient()
    result = client.post("/api/meetingroom/cancel", {"id": booking_id})
    format_output(result, format)


@room.command(name="my")
@click.option("--format", "-f", default="json")
def room_my(format):
    """我的会议预定"""
    client = EcologyClient()
    result = client.get("/api/meetingroom/my")
    format_output(result, format,
                  columns=["id", "roomname", "date", "starttime", "endtime", "topic", "status"])
