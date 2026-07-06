"""
Ecology CLI — 主入口

对标飞书 lark-cli 的三层命令架构：
  Shortcuts (+cmd) → API Commands → Raw API

业务域:
  flow        — 流程审批（待办/已办/审批/驳回/转办）
  contact     — 通讯录（用户/部门/分部查询）
  attendance  — 考勤（打卡/统计/请假/加班/出差）
  doc         — 文档管理（创建/搜索/附件）
  msg         — 消息通知（消息/待办/邮件/短信）
  hr          — 人资管理（员工/合同/培训/考核）
  calendar    — 日程会议（日程/会议室）
  api         — Raw API 兜底
  auth        — 认证管理
  config      — 配置管理
"""

import click
from . import __version__
from .auth import auth
from .commands.flow import flow
from .commands.contact import contact
from .commands.attendance import attendance
from .commands.doc import doc
from .commands.msg import msg
from .commands.hr import hr
from .commands.calendar import calendar
from .commands.api import api
from .commands.config_cmd import config


CONTEXT_SETTINGS = dict(
    help_option_names=["-h", "--help"],
    max_content_width=120,
)


@click.group(context_settings=CONTEXT_SETTINGS)
@click.version_option(version=__version__, prog_name="ecology-cli")
def cli():
    """
    ecology-cli — 泛微 Ecology OA Agent-native CLI

    对标飞书 lark-cli，面向 LLM/Agent 设计的泛微 OA 命令行工具。

    \b
    快速开始:
      ecology-cli config init       # 配置 OA 地址
      ecology-cli auth login        # 登录获取 Token
      ecology-cli flow +pending     # 查看待办
      ecology-cli flow +approve --id 12345  # 审批通过

    \b
    三层命令:
      ecology-cli flow +pending                # Shortcut（快捷）
      ecology-cli flow request list --status pending  # API Command
      ecology-cli api GET /api/workflow/pending        # Raw API
    """
    pass


# 注册子命令
cli.add_command(auth)
cli.add_command(config)
cli.add_command(flow)
cli.add_command(contact)
cli.add_command(attendance)
cli.add_command(doc)
cli.add_command(msg)
cli.add_command(hr)
cli.add_command(calendar)
cli.add_command(api)


if __name__ == "__main__":
    cli()
