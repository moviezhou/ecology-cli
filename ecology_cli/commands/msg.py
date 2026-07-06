"""
消息通知模块 — 对标 lark-cli im

覆盖泛微 Ecology 消息/通知/待办接口
"""

import click
from ..client import EcologyClient, format_output


@click.group()
def msg():
    """消息通知 — 发送消息/待办提醒/邮件通知"""
    pass


# ── Shortcuts ───────────────────────────────────────────────

@msg.command(name="+send")
@click.option("--to", "to_user", required=True, help="接收人 loginId（多个用逗号分隔）")
@click.option("--text", "-t", required=True, help="消息内容")
@click.option("--type", "msg_type", default="text",
              type=click.Choice(["text", "card", "link"]),
              help="消息类型")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def send_shortcut(to_user, text, msg_type, format, dry_run):
    """快捷：发送消息"""
    if dry_run:
        click.echo(f'POST /api/msg/send')
        click.echo(f'  data: {{"to":"{to_user}","type":"{msg_type}","content":"{text}"}}')
        return
    client = EcologyClient()
    result = client.post("/api/msg/send", {
        "to": to_user, "type": msg_type, "content": text,
    })
    format_output(result, format)


@msg.command(name="+todo")
@click.option("--to", "to_user", required=True, help="接收人 loginId")
@click.option("--title", "-t", required=True, help="待办标题")
@click.option("--url", "-u", help="待办链接")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def todo_shortcut(to_user, title, url, format, dry_run):
    """快捷：发送待办提醒"""
    if dry_run:
        click.echo(f'POST /api/msg/send/todo')
        click.echo(f'  data: {{"to":"{to_user}","title":"{title}","url":"{url or ""}"}}')
        return
    client = EcologyClient()
    data = {"to": to_user, "title": title}
    if url:
        data["url"] = url
    result = client.post("/api/msg/send/todo", data)
    format_output(result, format)


@msg.command(name="+email")
@click.option("--to", "to_addr", required=True, help="收件人邮箱（多个用逗号分隔）")
@click.option("--subject", "-s", required=True, help="邮件主题")
@click.option("--body", "-b", required=True, help="邮件正文")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def email_shortcut(to_addr, subject, body, format, dry_run):
    """快捷：发送邮件通知"""
    if dry_run:
        click.echo(f'POST /api/msg/send/email')
        return
    client = EcologyClient()
    result = client.post("/api/msg/send/email", {
        "to": to_addr, "subject": subject, "content": body,
    })
    format_output(result, format)


# ── API Commands ────────────────────────────────────────────

@msg.group()
def send():
    """发送消息 API"""
    pass


@send.command(name="message")
@click.option("--to", "to_user", required=True, help="接收人 loginId")
@click.option("--type", "msg_type", required=True,
              type=click.Choice(["text", "card", "link"]))
@click.option("--content", "-c", required=True, help="消息内容")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def send_message(to_user, msg_type, content, format, dry_run):
    """发送系统消息"""
    if dry_run:
        click.echo(f'POST /api/msg/send {{"to":"{to_user}","type":"{msg_type}"}}')
        return
    client = EcologyClient()
    result = client.post("/api/msg/send", {
        "to": to_user, "type": msg_type, "content": content,
    })
    format_output(result, format)


@send.command(name="todo")
@click.option("--to", "to_user", required=True, help="接收人 loginId")
@click.option("--title", "-t", required=True, help="待办标题")
@click.option("--url", "-u", help="待办链接")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def send_todo(to_user, title, url, format, dry_run):
    """发送待办提醒"""
    if dry_run:
        click.echo(f'POST /api/msg/send/todo')
        return
    client = EcologyClient()
    data = {"to": to_user, "title": title}
    if url:
        data["url"] = url
    result = client.post("/api/msg/send/todo", data)
    format_output(result, format)


@send.command(name="email")
@click.option("--to", "to_addr", required=True, help="收件人邮箱")
@click.option("--subject", "-s", required=True, help="邮件主题")
@click.option("--content", "-c", required=True, help="邮件正文")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def send_email(to_addr, subject, content, format, dry_run):
    """发送邮件通知"""
    if dry_run:
        click.echo(f'POST /api/msg/send/email')
        return
    client = EcologyClient()
    result = client.post("/api/msg/send/email", {
        "to": to_addr, "subject": subject, "content": content,
    })
    format_output(result, format)


@send.command(name="sms")
@click.option("--to", "to_phone", required=True, help="手机号")
@click.option("--content", "-c", required=True, help="短信内容")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def send_sms(to_phone, content, format, dry_run):
    """发送短信通知"""
    if dry_run:
        click.echo(f'POST /api/msg/send/sms')
        return
    client = EcologyClient()
    result = client.post("/api/msg/send/sms", {
        "to": to_phone, "content": content,
    })
    format_output(result, format)


@msg.group()
def template():
    """消息模板 API"""
    pass


@template.command(name="list")
@click.option("--format", "-f", default="json")
def template_list(format):
    """消息模板列表"""
    client = EcologyClient()
    result = client.get("/api/msg/template/list")
    format_output(result, format, columns=["id", "name", "type", "content"])
