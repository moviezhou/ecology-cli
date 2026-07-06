"""
Raw API 兜底命令 — 对标 lark-cli 的 `lark-cli api` 机制

允许调用任意泛微 Ecology RESTful 接口，覆盖未封装的端点
"""

import json
import click
from ..client import EcologyClient, format_output


@click.group()
def api():
    """Raw API — 直接调用任意泛微接口（兜底全覆盖）"""
    pass


@api.command(name="GET")
@click.argument("path")
@click.option("--params", "-p", help="URL 查询参数 JSON")
@click.option("--format", "-f", default="json")
@click.option("--raw", is_flag=True, help="返回原始响应体（用于文件下载）")
def api_get(path, params, format, raw):
    """GET 请求任意接口

    示例:
      ecology-cli api GET /api/hrm/user/get --params '{"loginid":"zhangsan"}'
    """
    client = EcologyClient()
    p = json.loads(params) if params else None

    if raw:
        content = client.get(path, p, raw=True)
        # 输出到 stdout（可用于管道）
        import sys
        sys.stdout.buffer.write(content)
        return

    result = client.get(path, p)
    format_output(result, format)


@api.command(name="POST")
@click.argument("path")
@click.option("--data", "-d", help="请求体 JSON（会转为 form-urlencoded）")
@click.option("--params", "-p", help="URL 查询参数 JSON")
@click.option("--format", "-f", default="json")
def api_post(path, data, params, format):
    """POST 请求任意接口

    示例:
      ecology-cli api POST /api/workflow/paService/getToDoWorkflowRequestList -d '{"pageSize":"5","pageNo":"1"}'
    """
    client = EcologyClient()
    d = json.loads(data) if data else None
    p = json.loads(params) if params else None
    result = client.post(path, d, p)
    format_output(result, format)


@api.command(name="PUT")
@click.argument("path")
@click.option("--data", "-d", help="请求体 JSON")
@click.option("--format", "-f", default="json")
def api_put(path, data, format):
    """PUT 请求"""
    client = EcologyClient()
    d = json.loads(data) if data else None
    result = client.put(path, d)
    format_output(result, format)


@api.command(name="DELETE")
@click.argument("path")
@click.option("--params", "-p", help="URL 查询参数 JSON")
@click.option("--format", "-f", default="json")
def api_delete(path, params, format):
    """DELETE 请求"""
    client = EcologyClient()
    p = json.loads(params) if params else None
    result = client.delete(path, p)
    format_output(result, format)
