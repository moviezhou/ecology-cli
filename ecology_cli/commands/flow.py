"""
流程审批模块 — 对标 lark-cli approval

泛微 Ecology 9 对外 HTTP 接口（paService 系列）：
  - getToDoWorkflowRequestList   待办列表
  - getMyWorkflowRequestList     我的请求列表
  - getForwardWorkflowRequestList 转发列表
  - doCreateRequest              创建流程
  - getRequestLog                流程审批日志

注意：E9 对外接口只开放了 paService 系列，其他如审批/驳回/转办等操作
需要通过 WebService 或 E-code 二开接口实现。
"""

import json
import click
from ..client import EcologyClient, format_output


# E9 流程接口返回字段说明：
# requestId      流程ID
# requestName    流程标题
# creatorId      创建人ID
# creatorName    创建人姓名
# creatorDepartmentName  创建部门
# createTime     创建时间
# receiveTime    接收时间
# lastOperateTime 最后操作时间
# currentNodeName 当前节点
# status         流程状态
# requestLevel   紧急程度 (0正常 1重要 2紧急)
# workflowBaseInfo.workflowName  流程类型
# workflowBaseInfo.formId        表单ID
# workflowBaseInfo.workflowId    工作流ID


@click.group()
def flow():
    """流程审批 — 待办/我的请求/流程详情/创建"""
    pass


# ── Shortcuts (+ 前缀) ──────────────────────────────────────

@flow.command(name="+pending")
@click.option("--userid", "-u", default=None, help="用户 ID（默认配置文件中的默认用户）")
@click.option("--page-size", "-n", default=20, help="每页条数")
@click.option("--format", "-f", default="json", help="输出格式: json/table/csv")
@click.option("--dry-run", is_flag=True, help="预览请求但不实际执行")
def pending_shortcut(userid, page_size, format, dry_run):
    """快捷：查询待办列表"""
    if dry_run:
        click.echo("POST /api/workflow/paService/getToDoWorkflowRequestList")
        click.echo(f'  data: pageSize={page_size}&pageNo=1')
        return

    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getToDoWorkflowRequestList",
        data={"pageSize": str(page_size), "pageNo": "1"},
    )
    format_output(result, format, columns=[
        "requestId", "requestName", "creatorName", "createTime",
        "currentNodeName", "status"
    ])


@flow.command(name="+mine")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--page-size", "-n", default=20, help="每页条数")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def mine_shortcut(userid, page_size, format, dry_run):
    """快捷：查询我的请求列表"""
    if dry_run:
        click.echo("POST /api/workflow/paService/getMyWorkflowRequestList")
        return

    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getMyWorkflowRequestList",
        data={"pageSize": str(page_size), "pageNo": "1"},
    )
    format_output(result, format, columns=[
        "requestId", "requestName", "creatorName", "createTime",
        "currentNodeName", "status"
    ])


@flow.command(name="+forward")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--page-size", "-n", default=20, help="每页条数")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def forward_shortcut(userid, page_size, format, dry_run):
    """快捷：查询转发给我的流程列表"""
    if dry_run:
        click.echo("POST /api/workflow/paService/getForwardWorkflowRequestList")
        return

    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getForwardWorkflowRequestList",
        data={"pageSize": str(page_size), "pageNo": "1"},
    )
    format_output(result, format, columns=[
        "requestId", "requestName", "creatorName", "createTime",
        "currentNodeName", "status"
    ])


@flow.command(name="+log")
@click.option("--id", "request_id", required=True, help="流程 ID (requestId)")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def log_shortcut(request_id, userid, format, dry_run):
    """快捷：查看流程审批日志"""
    if dry_run:
        click.echo(f"GET /api/workflow/paService/getRequestLog?requestId={request_id}")
        return

    client = EcologyClient(userid=userid or "972")
    result = client.get(
        "/api/workflow/paService/getRequestLog",
        params={"requestId": request_id},
    )
    format_output(result, format)


@flow.command(name="+list")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def list_shortcut(userid, format, dry_run):
    """快捷：查看可创建的流程列表"""
    if dry_run:
        click.echo("POST /api/workflow/paService/getCreateWorkflowList")
        return

    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getCreateWorkflowList",
        data={},
    )
    format_output(result, format, columns=[
        "workflowId", "workflowName", "workflowTypeName", "formId"
    ])


@flow.command(name="+create")
@click.option("--workflow-id", "-w", required=True, help="工作流 ID (workflowId)")
@click.option("--name", "-n", required=True, help="流程标题 (requestName)")
@click.option("--data", "-d", default="{}", help="表单数据 JSON")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def create_shortcut(workflow_id, name, data, userid, format, dry_run):
    """快捷：创建流程请求"""
    if dry_run:
        click.echo(f"POST /api/workflow/paService/doCreateRequest")
        click.echo(f'  workflowId={workflow_id}, requestName={name}')
        return

    client = EcologyClient(userid=userid or "972")
    try:
        form_data = json.loads(data) if isinstance(data, str) else data
    except json.JSONDecodeError as e:
        raise click.ClickException(f"表单数据 JSON 解析失败: {e}")

    result = client.post(
        "/api/workflow/paService/doCreateRequest",
        data={
            "workflowId": str(workflow_id),
            "requestName": name,
            "mainData": json.dumps(form_data, ensure_ascii=False),
        },
    )
    format_output(result, format)


# ── API Commands (1:1 映射) ─────────────────────────────────

@flow.group()
def request():
    """流程请求 API 命令"""
    pass


@request.command(name="list")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--format", "-f", default="json")
def request_list(userid, format):
    """查询可创建的流程列表"""
    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getCreateWorkflowList",
        data={},
    )
    format_output(result, format, columns=[
        "workflowId", "workflowName", "workflowTypeName", "formId"
    ])


@request.command(name="todo")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--page-size", "-n", default=20, help="每页条数")
@click.option("--page-no", "-p", default=1, help="页码")
@click.option("--format", "-f", default="json")
def request_todo(userid, page_size, page_no, format):
    """查询待办流程列表"""
    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getToDoWorkflowRequestList",
        data={"pageSize": str(page_size), "pageNo": str(page_no)},
    )
    format_output(result, format, columns=[
        "requestId", "requestName", "creatorName", "createTime",
        "currentNodeName", "status"
    ])


@request.command(name="mine")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--page-size", "-n", default=20, help="每页条数")
@click.option("--page-no", "-p", default=1, help="页码")
@click.option("--format", "-f", default="json")
def request_mine(userid, page_size, page_no, format):
    """查询我的请求列表"""
    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getMyWorkflowRequestList",
        data={"pageSize": str(page_size), "pageNo": str(page_no)},
    )
    format_output(result, format, columns=[
        "requestId", "requestName", "creatorName", "createTime",
        "currentNodeName", "status"
    ])


@request.command(name="forward")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--page-size", "-n", default=20, help="每页条数")
@click.option("--page-no", "-p", default=1, help="页码")
@click.option("--format", "-f", default="json")
def request_forward(userid, page_size, page_no, format):
    """查询转发给我的流程列表"""
    client = EcologyClient(userid=userid or "972")
    result = client.post(
        "/api/workflow/paService/getForwardWorkflowRequestList",
        data={"pageSize": str(page_size), "pageNo": str(page_no)},
    )
    format_output(result, format, columns=[
        "requestId", "requestName", "creatorName", "createTime",
        "currentNodeName", "status"
    ])


@request.command(name="log")
@click.option("--id", "request_id", required=True, help="流程 ID (requestId)")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--format", "-f", default="json")
def request_log(request_id, userid, format):
    """查看流程审批日志"""
    client = EcologyClient(userid=userid or "972")
    result = client.get(
        "/api/workflow/paService/getRequestLog",
        params={"requestId": request_id},
    )
    format_output(result, format)


@request.command(name="create")
@click.option("--workflow-id", "-w", required=True, help="工作流 ID (workflowId)")
@click.option("--name", "-n", required=True, help="流程标题 (requestName)")
@click.option("--data", "-d", required=True, help="表单数据 JSON (mainData)")
@click.option("--userid", "-u", default=None, help="用户 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def request_create(workflow_id, name, data, userid, format, dry_run):
    """创建流程请求"""
    if dry_run:
        click.echo(f"POST /api/workflow/paService/doCreateRequest")
        click.echo(f"  workflowId={workflow_id}, requestName={name}")
        return

    client = EcologyClient(userid=userid or "972")
    try:
        form_data = json.loads(data) if isinstance(data, str) else data
    except json.JSONDecodeError as e:
        raise click.ClickException(f"JSON 解析失败: {e}")

    result = client.post(
        "/api/workflow/paService/doCreateRequest",
        data={
            "workflowId": str(workflow_id),
            "requestName": name,
            "mainData": json.dumps(form_data, ensure_ascii=False),
        },
    )
    format_output(result, format)
