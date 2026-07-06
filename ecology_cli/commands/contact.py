"""
通讯录模块 — 对标 lark-cli contact

覆盖泛微 Ecology 用户/部门/分部查询接口
"""

import click
from ..client import EcologyClient, format_output


@click.group()
def contact():
    """通讯录 — 用户/部门/分部查询"""
    pass


# ── Shortcuts ───────────────────────────────────────────────

@contact.command(name="+search")
@click.option("--name", "-n", help="姓名（模糊搜索）")
@click.option("--dept", "-d", help="部门名称")
@click.option("--page-size", "-s", default=20, help="每页条数")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def search_shortcut(name, dept, page_size, format, dry_run):
    """快捷：搜索用户"""
    if dry_run:
        click.echo("POST /api/hrm/user/search")
        click.echo(f'  params: {{"name":"{name or ""}","department":"{dept or ""}","pagesize":{page_size}}}')
        return

    client = EcologyClient()
    params = {"pagesize": page_size}
    if name:
        params["lastname"] = name
    if dept:
        params["department"] = dept
    result = client.post("/api/hrm/user/search", params)
    format_output(result, format,
                  columns=["id", "loginid", "lastname", "department", "title"])


@contact.command(name="+me")
@click.option("--format", "-f", default="json")
def me_shortcut(format):
    """快捷：查看当前用户信息"""
    client = EcologyClient()
    result = client.get("/api/hrm/user/getinfo")
    format_output(result, format)


@contact.command(name="+dept-tree")
@click.option("--subcompany", "-s", help="分部 ID（限定某分部下）")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def dept_tree_shortcut(subcompany, format, dry_run):
    """快捷：查看部门树"""
    if dry_run:
        click.echo("GET /api/hrm/department/tree")
        return

    client = EcologyClient()
    params = {}
    if subcompany:
        params["subcompanyid"] = subcompany
    result = client.get("/api/hrm/department/tree", params)
    format_output(result, format)


# ── API Commands ────────────────────────────────────────────

@contact.group()
def user():
    """用户 API"""
    pass


@user.command(name="get")
@click.option("--loginid", "-l", help="登录 ID")
@click.option("--id", "user_id", help="用户 ID")
@click.option("--format", "-f", default="json")
def user_get(loginid, user_id, format):
    """获取用户信息"""
    client = EcologyClient()
    params = {}
    if loginid:
        params["loginid"] = loginid
    if user_id:
        params["id"] = user_id
    result = client.get("/api/hrm/user/get", params)
    format_output(result, format)


@user.command(name="search")
@click.option("--name", "-n", help="姓名")
@click.option("--dept", "-d", help="部门")
@click.option("--page-size", "-s", default=20)
@click.option("--page-all", is_flag=True)
@click.option("--format", "-f", default="json")
def user_search(name, dept, page_size, page_all, format):
    """搜索用户"""
    client = EcologyClient()
    params = {"pagesize": page_size}
    if name:
        params["lastname"] = name
    if dept:
        params["department"] = dept
    result = client.paginate("/api/hrm/user/search", params=params,
                             page_all=page_all, method="POST")
    format_output(result, format,
                  columns=["id", "loginid", "lastname", "department", "title"])


@user.command(name="list")
@click.option("--dept-id", "-d", help="部门 ID")
@click.option("--subcompany-id", "-s", help="分部 ID")
@click.option("--page-size", "-n", default=20)
@click.option("--page-all", is_flag=True)
@click.option("--format", "-f", default="json")
def user_list(dept_id, subcompany_id, page_size, page_all, format):
    """列出部门/分部下的人员"""
    client = EcologyClient()
    params = {"pagesize": page_size}
    if dept_id:
        params["departmentid"] = dept_id
    if subcompany_id:
        params["subcompanyid"] = subcompany_id
    result = client.paginate("/api/hrm/user/list", params=params,
                             page_all=page_all, method="GET")
    format_output(result, format,
                  columns=["id", "loginid", "lastname", "department", "title"])


@contact.group()
def department():
    """部门 API"""
    pass


@department.command(name="tree")
@click.option("--subcompany-id", "-s", help="分部 ID")
@click.option("--format", "-f", default="json")
def dept_tree(subcompany_id, format):
    """部门树"""
    client = EcologyClient()
    params = {}
    if subcompany_id:
        params["subcompanyid"] = subcompany_id
    result = client.get("/api/hrm/department/tree", params)
    format_output(result, format)


@department.command(name="list")
@click.option("--subcompany-id", "-s", help="分部 ID")
@click.option("--format", "-f", default="json")
def dept_list(subcompany_id, format):
    """部门列表"""
    client = EcologyClient()
    params = {}
    if subcompany_id:
        params["subcompanyid"] = subcompany_id
    result = client.get("/api/hrm/department/list", params)
    format_output(result, format, columns=["id", "name", "parentid", "subcompanyid"])


@contact.group()
def subcompany():
    """分部 API"""
    pass


@subcompany.command(name="list")
@click.option("--format", "-f", default="json")
def subcompany_list(format):
    """分部列表"""
    client = EcologyClient()
    result = client.get("/api/hrm/subcompany/list")
    format_output(result, format, columns=["id", "name", "outkey"])


@contact.group()
def role():
    """角色 API"""
    pass


@role.command(name="list")
@click.option("--format", "-f", default="json")
def role_list(format):
    """角色列表"""
    client = EcologyClient()
    result = client.get("/api/hrm/role/list")
    format_output(result, format, columns=["id", "name", "description"])
