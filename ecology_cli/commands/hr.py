"""
人资管理模块 — 泛微特色优势域（lark-cli 不覆盖）

覆盖泛微 Ecology HRM 接口：员工档案/合同/培训/考核
"""

import click
from ..client import EcologyClient, format_output


@click.group()
def hr():
    """人资管理 — 员工档案/合同/培训/考核（泛微特色域）"""
    pass


# ── Shortcuts ───────────────────────────────────────────────

@hr.command(name="+employee")
@click.option("--id", "employee_id", help="员工 ID")
@click.option("--loginid", "-l", help="登录 ID")
@click.option("--name", "-n", help="姓名（模糊搜索）")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def employee_shortcut(employee_id, loginid, name, format, dry_run):
    """快捷：查询员工信息"""
    if dry_run:
        click.echo("GET /api/hrm/employee/get")
        return

    client = EcologyClient()
    if employee_id:
        result = client.get("/api/hrm/employee/get", {"id": employee_id})
    elif loginid:
        result = client.get("/api/hrm/employee/get", {"loginid": loginid})
    elif name:
        result = client.post("/api/hrm/employee/search", {"lastname": name})
    else:
        raise click.ClickException("请提供 --id、--loginid 或 --name 参数")
    format_output(result, format)


@hr.command(name="+onboarding")
@click.option("--name", "-n", required=True, help="员工姓名")
@click.option("--dept", "-d", required=True, help="部门 ID")
@click.option("--position", "-p", help="岗位")
@click.option("--entry-date", "-e", required=True, help="入职日期 YYYY-MM-DD")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def onboarding_shortcut(name, dept, position, entry_date, format, dry_run):
    """快捷：员工入职登记"""
    if dry_run:
        click.echo(f'POST /api/hrm/employee/create')
        click.echo(f'  data: {{"lastname":"{name}","department":"{dept}","entrydate":"{entry_date}"}}')
        return
    client = EcologyClient()
    data = {
        "lastname": name,
        "department": dept,
        "entrydate": entry_date,
    }
    if position:
        data["title"] = position
    result = client.post("/api/hrm/employee/create", data)
    format_output(result, format)


# ── API Commands ────────────────────────────────────────────

@hr.group()
def employee():
    """员工 API"""
    pass


@employee.command(name="get")
@click.option("--id", "employee_id", help="员工 ID")
@click.option("--loginid", "-l", help="登录 ID")
@click.option("--format", "-f", default="json")
def employee_get(employee_id, loginid, format):
    """获取员工信息"""
    client = EcologyClient()
    params = {}
    if employee_id:
        params["id"] = employee_id
    if loginid:
        params["loginid"] = loginid
    result = client.get("/api/hrm/employee/get", params)
    format_output(result, format)


@employee.command(name="search")
@click.option("--name", "-n", help="姓名")
@click.option("--dept", "-d", help="部门 ID")
@click.option("--status", "-s", help="在职状态 (active/resigned)")
@click.option("--page-size", "-n", default=20)
@click.option("--page-all", is_flag=True)
@click.option("--format", "-f", default="json")
def employee_search(name, dept, status, page_size, page_all, format):
    """搜索员工"""
    client = EcologyClient()
    params = {"pagesize": page_size}
    if name:
        params["lastname"] = name
    if dept:
        params["department"] = dept
    if status:
        params["status"] = status
    result = client.paginate("/api/hrm/employee/search", params=params,
                             page_all=page_all, method="POST")
    format_output(result, format,
                  columns=["id", "loginid", "lastname", "department", "title", "status"])


@employee.command(name="create")
@click.option("--data", "-d", required=True, help="员工数据 JSON")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def employee_create(data, format, dry_run):
    """新建员工"""
    import json as jsonmod
    if dry_run:
        click.echo("POST /api/hrm/employee/create")
        return
    try:
        emp_data = jsonmod.loads(data) if isinstance(data, str) else data
    except jsonmod.JSONDecodeError as e:
        raise click.ClickException(f"JSON 解析失败: {e}")
    client = EcologyClient()
    result = client.post("/api/hrm/employee/create", emp_data)
    format_output(result, format)


@employee.command(name="update")
@click.option("--id", "employee_id", required=True, help="员工 ID")
@click.option("--data", "-d", required=True, help="更新数据 JSON")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def employee_update(employee_id, data, format, dry_run):
    """更新员工信息"""
    import json as jsonmod
    if dry_run:
        click.echo(f'POST /api/hrm/employee/update {{"id":"{employee_id}"}}')
        return
    try:
        emp_data = jsonmod.loads(data) if isinstance(data, str) else data
    except jsonmod.JSONDecodeError as e:
        raise click.ClickException(f"JSON 解析失败: {e}")
    emp_data["id"] = employee_id
    client = EcologyClient()
    result = client.post("/api/hrm/employee/update", emp_data)
    format_output(result, format)


@employee.command(name="transfer")
@click.option("--id", "employee_id", required=True, help="员工 ID")
@click.option("--to-dept", "-d", required=True, help="目标部门 ID")
@click.option("--to-position", "-p", help="新岗位")
@click.option("--date", "-D", required=True, help="调动日期 YYYY-MM-DD")
@click.option("--reason", "-r", help="调动原因")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def employee_transfer(employee_id, to_dept, to_position, date, reason, format, dry_run):
    """员工调动"""
    if dry_run:
        click.echo(f'POST /api/hrm/employee/transfer')
        return
    client = EcologyClient()
    data = {
        "id": employee_id,
        "department": to_dept,
        "transferdate": date,
    }
    if to_position:
        data["title"] = to_position
    if reason:
        data["reason"] = reason
    result = client.post("/api/hrm/employee/transfer", data)
    format_output(result, format)


@employee.command(name="resign")
@click.option("--id", "employee_id", required=True, help="员工 ID")
@click.option("--date", "-d", required=True, help="离职日期 YYYY-MM-DD")
@click.option("--reason", "-r", help="离职原因")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def employee_resign(employee_id, date, reason, format, dry_run):
    """员工离职"""
    if dry_run:
        click.echo(f'POST /api/hrm/employee/resign')
        return
    client = EcologyClient()
    data = {"id": employee_id, "resigndate": date}
    if reason:
        data["reason"] = reason
    result = client.post("/api/hrm/employee/resign", data)
    format_output(result, format)


@hr.group()
def contract():
    """合同 API"""
    pass


@contract.command(name="list")
@click.option("--employee-id", "-e", help="员工 ID")
@click.option("--status", "-s", help="合同状态")
@click.option("--format", "-f", default="json")
def contract_list(employee_id, status, format):
    """合同列表"""
    client = EcologyClient()
    params = {}
    if employee_id:
        params["employeeid"] = employee_id
    if status:
        params["status"] = status
    result = client.get("/api/hrm/contract/list", params)
    format_output(result, format,
                  columns=["id", "employeeid", "type", "startdate", "enddate", "status"])


@contract.command(name="renew")
@click.option("--id", "contract_id", required=True, help="合同 ID")
@click.option("--end-date", "-e", required=True, help="续签截止日期 YYYY-MM-DD")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def contract_renew(contract_id, end_date, format, dry_run):
    """合同续签"""
    if dry_run:
        click.echo(f'POST /api/hrm/contract/renew')
        return
    client = EcologyClient()
    result = client.post("/api/hrm/contract/renew", {
        "id": contract_id, "enddate": end_date,
    })
    format_output(result, format)


@hr.group()
def train():
    """培训 API"""
    pass


@train.command(name="plan")
@click.option("--format", "-f", default="json")
def train_plan(format):
    """培训计划列表"""
    client = EcologyClient()
    result = client.get("/api/hrm/train/plan/list")
    format_output(result, format,
                  columns=["id", "name", "startdate", "enddate", "status"])


@train.command(name="record")
@click.option("--employee-id", "-e", help="员工 ID")
@click.option("--format", "-f", default="json")
def train_record(employee_id, format):
    """培训记录"""
    client = EcologyClient()
    params = {}
    if employee_id:
        params["employeeid"] = employee_id
    result = client.get("/api/hrm/train/record", params)
    format_output(result, format,
                  columns=["id", "employeeid", "planname", "date", "result"])


@hr.group()
def performance():
    """考核 API"""
    pass


@performance.command(name="list")
@click.option("--employee-id", "-e", help="员工 ID")
@click.option("--period", "-p", help="考核周期")
@click.option("--format", "-f", default="json")
def performance_list(employee_id, period, format):
    """考核列表"""
    client = EcologyClient()
    params = {}
    if employee_id:
        params["employeeid"] = employee_id
    if period:
        params["period"] = period
    result = client.get("/api/hrm/performance/list", params)
    format_output(result, format,
                  columns=["id", "employeeid", "period", "score", "grade", "status"])


@performance.command(name="result")
@click.option("--id", "perf_id", required=True, help="考核 ID")
@click.option("--format", "-f", default="json")
def performance_result(perf_id, format):
    """考核结果"""
    client = EcologyClient()
    result = client.get("/api/hrm/performance/result", {"id": perf_id})
    format_output(result, format)
