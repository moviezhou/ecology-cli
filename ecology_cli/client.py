"""
HTTP 客户端 — 统一请求封装、错误处理、输出格式化

泛微 E9 认证方式：
  所有业务接口的认证参数通过 HTTP Header 传递：
    appid:  许可证号
    token:  通过 applytoken 获取
    userid: RSA 加密后的用户 ID
"""

import json
import sys
import click
import requests
from typing import Optional, Union

from .config import load_config, get_token
from .auth import ensure_token, encrypt_userid, get_auth_headers


class EcologyAPIError(Exception):
    """泛微 API 调用异常"""
    def __init__(self, message: str, code: int = -1, response: dict = None):
        self.code = code
        self.response = response or {}
        super().__init__(message)


class EcologyClient:
    """
    泛微 Ecology RESTful API 客户端

    自动处理：
    - AppID + RSA + Token 认证（参数在 HTTP Header）
    - 请求封装（统一 headers、超时）
    - 错误处理（HTTP 异常 + 业务异常）
    - 分页支持
    """

    def __init__(self, auto_auth: bool = True, userid: str = None):
        """
        Args:
            auto_auth: 是否自动获取 Token
            userid: 用户 ID（泛微 HrmResource 表主键，如 "972"）
                    不传则从配置文件读取 default_userid
        """
        cfg = load_config()
        self.base_url = cfg.get("base_url", "").rstrip("/")
        self.timeout = cfg.get("timeout", 30)
        self.auto_auth = auto_auth
        self.userid = str(userid or cfg.get("default_userid", "1"))

        if not self.base_url:
            raise click.ClickException(
                "未配置 OA 地址。请先运行: ecology-cli config init"
            )

    def _get_headers(self, userid: str = None) -> dict:
        """获取认证 Headers"""
        if not self.auto_auth:
            token = get_token()
            if not token:
                raise click.ClickException("未登录，请先运行: ecology-cli auth login")
            cfg = load_config()
            headers = {"appid": cfg["appid"], "token": token}
            uid = userid or self.userid
            if uid and cfg.get("spk"):
                headers["userid"] = encrypt_userid(uid, cfg["spk"])
            return headers
        return get_auth_headers(userid or self.userid)

    def _make_request(self, method: str, path: str,
                      params: dict = None, data: dict = None,
                      raw_response: bool = False,
                      userid: str = None) -> Union[dict, bytes]:
        """发送 API 请求"""
        headers = self._get_headers(userid)
        url = f"{self.base_url}{path}"

        # 泛微 E9 业务接口默认用 form-urlencoded
        if "Content-Type" not in headers:
            headers["Content-Type"] = "application/x-www-form-urlencoded; charset=utf-8"

        # 使用独立 Session 禁用 Cookie（官方文档强调：禁用所有 Cookie 传递）
        session = requests.Session()
        session.cookies.clear()

        try:
            resp = session.request(
                method=method.upper(),
                url=url,
                params=params,
                data=data if data else None,
                headers=headers,
                timeout=self.timeout,
                cookies={},  # 不传递任何 Cookie
            )
        except requests.ConnectionError as e:
            raise click.ClickException(f"连接失败: {e}")
        except requests.Timeout:
            raise click.ClickException(f"请求超时（{self.timeout}s）")

        if raw_response:
            resp.raise_for_status()
            return resp.content

        resp.raise_for_status()

        try:
            result = resp.json()
        except json.JSONDecodeError:
            return {"raw": resp.text}

        # 泛微业务错误码检查
        if isinstance(result, dict) and "code" in result:
            code = result.get("code")
            # 成功码可能是 0, "0", 200, "200", "SUCCESS", 或 None（无 code 字段）
            if code not in (0, "0", 200, "200", "SUCCESS", None):
                msg = result.get("msg") or result.get("message") or "未知错误"
                raise EcologyAPIError(msg, code, result)

        return result

    def get(self, path: str, params: dict = None, raw: bool = False,
            userid: str = None):
        """GET 请求"""
        return self._make_request("GET", path, params=params, raw_response=raw,
                                  userid=userid)

    def post(self, path: str, data: dict = None, params: dict = None,
             userid: str = None):
        """POST 请求"""
        return self._make_request("POST", path, params=params, data=data,
                                  userid=userid)

    def put(self, path: str, data: dict = None, userid: str = None):
        """PUT 请求"""
        return self._make_request("PUT", path, data=data, userid=userid)

    def delete(self, path: str, params: dict = None, userid: str = None):
        """DELETE 请求"""
        return self._make_request("DELETE", path, params=params, userid=userid)

    def paginate(self, path: str, params: dict = None, data: dict = None,
                 page_all: bool = False, page_limit: int = 0,
                 page_size_key: str = "pagesize", page_no_key: str = "pageNo",
                 data_key: str = "data", method: str = "POST"):
        """分页查询"""
        if not page_all:
            if method == "GET":
                return self.get(path, params)
            return self.post(path, data or params or {})

        all_items = []
        page_no = 1
        page_count = 0

        while True:
            req_data = dict(data or params or {})
            req_data[page_no_key] = page_no
            req_data[page_size_key] = req_data.get(page_size_key, 50)

            if method == "GET":
                result = self.get(path, req_data)
            else:
                result = self.post(path, req_data)

            page_count += 1

            items = result
            if isinstance(result, dict):
                items = result.get(data_key) or result.get("datas") or result.get("list") or []
                if isinstance(items, dict):
                    items = items.get("list", items.get("rows", []))

            if isinstance(items, list):
                all_items.extend(items)

            total = result.get("total", 0) if isinstance(result, dict) else 0
            if total and len(all_items) >= total:
                break
            if not items or (isinstance(items, list) and len(items) < req_data[page_size_key]):
                break
            if page_limit and page_count >= page_limit:
                break

            page_no += 1

        return {"data": all_items, "total": len(all_items), "pages": page_count}


# ── 输出格式化 ──────────────────────────────────────────────

def format_output(data, fmt: str = "json", columns: list = None):
    """格式化输出"""
    if fmt == "raw":
        if isinstance(data, dict) and "raw" in data:
            click.echo(data["raw"])
        else:
            click.echo(str(data))
        return

    if fmt == "json":
        click.echo(json.dumps(data, ensure_ascii=False, indent=2))
        return

    if fmt == "csv":
        _output_csv(data, columns)
        return

    if fmt == "table":
        _output_table(data, columns)
        return

    click.echo(json.dumps(data, ensure_ascii=False, indent=2))


def _output_table(data, columns: list = None):
    """表格输出"""
    from rich.console import Console
    from rich.table import Table

    console = Console()

    items = data
    if isinstance(data, dict):
        for key in ("data", "datas", "list", "rows", "records"):
            if key in data and isinstance(data[key], list):
                items = data[key]
                break
        if not isinstance(items, list):
            items = [data]

    if not items:
        click.echo("(无数据)")
        return

    if not isinstance(items, list):
        items = [items]

    if not columns and items:
        if isinstance(items[0], dict):
            columns = list(items[0].keys())
        else:
            columns = ["value"]

    table = Table(show_lines=False, header_style="bold cyan")

    for col in columns:
        table.add_column(str(col), overflow="fold")

    for item in items:
        if isinstance(item, dict):
            row = [str(item.get(col, "")) for col in columns]
        else:
            row = [str(item)]
        table.add_row(*row)

    console.print(table)


def _output_csv(data, columns: list = None):
    """CSV 输出"""
    import csv
    import io

    items = data
    if isinstance(data, dict):
        for key in ("data", "datas", "list", "rows", "records"):
            if key in data and isinstance(data[key], list):
                items = data[key]
                break
        if not isinstance(items, list):
            items = [data]

    if not items:
        return

    if not isinstance(items, list):
        items = [items]

    if not columns and items and isinstance(items[0], dict):
        columns = list(items[0].keys())

    output = io.StringIO()
    writer = csv.writer(output)

    if columns:
        writer.writerow(columns)

    for item in items:
        if isinstance(item, dict):
            writer.writerow([item.get(col, "") for col in (columns or [])])
        else:
            writer.writerow([str(item)])

    click.echo(output.getvalue().rstrip())
