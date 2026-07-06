"""
文档管理模块 — 对标 lark-cli docs + drive

覆盖泛微 Ecology 文档/附件接口
"""

import click
from ..client import EcologyClient, format_output


@click.group()
def doc():
    """文档管理 — 创建/搜索/附件上传下载"""
    pass


# ── Shortcuts ───────────────────────────────────────────────

@doc.command(name="+search")
@click.option("--keyword", "-k", required=True, help="搜索关键词")
@click.option("--page-size", "-n", default=20)
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def search_shortcut(keyword, page_size, format, dry_run):
    """快捷：搜索文档"""
    if dry_run:
        click.echo(f'POST /api/doc/search {{"keyword":"{keyword}","pagesize":{page_size}}}')
        return
    client = EcologyClient()
    result = client.post("/api/doc/search", {
        "keyword": keyword, "pagesize": page_size,
    })
    format_output(result, format, columns=["id", "name", "creator", "createdate", "category"])


@doc.command(name="+create")
@click.option("--title", "-t", required=True, help="文档标题")
@click.option("--content", "-c", default="", help="文档内容（Markdown）")
@click.option("--category", "-C", help="文档分类 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def create_shortcut(title, content, category, format, dry_run):
    """快捷：创建文档"""
    if dry_run:
        click.echo(f'POST /api/doc/create {{"title":"{title}"}}')
        return
    client = EcologyClient()
    data = {"title": title, "content": content}
    if category:
        data["category"] = category
    result = client.post("/api/doc/create", data)
    format_output(result, format)


@doc.command(name="+download")
@click.option("--id", "doc_id", required=True, help="文档 ID")
@click.option("--output", "-o", help="保存路径（默认输出到 stdout）")
@click.option("--format", "-f", default="json")
def download_shortcut(doc_id, output, format):
    """快捷：下载文档附件"""
    client = EcologyClient()
    if output:
        content = client.get(f"/api/attachment/download/{doc_id}", raw=True)
        with open(output, "wb") as f:
            f.write(content)
        click.echo(f"✓ 已保存到 {output}")
    else:
        result = client.get(f"/api/doc/get/{doc_id}")
        format_output(result, format)


# ── API Commands ────────────────────────────────────────────

@doc.group()
def document():
    """文档 API"""
    pass


@document.command(name="create")
@click.option("--title", "-t", required=True)
@click.option("--content", "-c", default="")
@click.option("--category", "-C", help="分类 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def doc_create(title, content, category, format, dry_run):
    """创建文档"""
    if dry_run:
        click.echo(f'POST /api/doc/create {{"title":"{title}"}}')
        return
    client = EcologyClient()
    data = {"title": title, "content": content}
    if category:
        data["category"] = category
    result = client.post("/api/doc/create", data)
    format_output(result, format)


@document.command(name="get")
@click.option("--id", "doc_id", required=True, help="文档 ID")
@click.option("--format", "-f", default="json")
def doc_get(doc_id, format):
    """获取文档详情"""
    client = EcologyClient()
    result = client.get(f"/api/doc/get/{doc_id}")
    format_output(result, format)


@document.command(name="update")
@click.option("--id", "doc_id", required=True, help="文档 ID")
@click.option("--title", "-t", help="新标题")
@click.option("--content", "-c", help="新内容")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def doc_update(doc_id, title, content, format, dry_run):
    """更新文档"""
    if dry_run:
        click.echo(f'POST /api/doc/update {{"id":"{doc_id}"}}')
        return
    client = EcologyClient()
    data = {"id": doc_id}
    if title:
        data["title"] = title
    if content:
        data["content"] = content
    result = client.post("/api/doc/update", data)
    format_output(result, format)


@document.command(name="delete")
@click.option("--id", "doc_id", required=True, help="文档 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def doc_delete(doc_id, format, dry_run):
    """删除文档"""
    if dry_run:
        click.echo(f'POST /api/doc/delete {{"id":"{doc_id}"}}')
        return
    client = EcologyClient()
    result = client.post("/api/doc/delete", {"id": doc_id})
    format_output(result, format)


@document.command(name="search")
@click.option("--keyword", "-k", required=True, help="搜索关键词")
@click.option("--category", "-C", help="分类 ID")
@click.option("--page-size", "-n", default=20)
@click.option("--page-all", is_flag=True)
@click.option("--format", "-f", default="json")
def doc_search(keyword, category, page_size, page_all, format):
    """搜索文档"""
    client = EcologyClient()
    params = {"keyword": keyword, "pagesize": page_size}
    if category:
        params["category"] = category
    result = client.paginate("/api/doc/search", params=params,
                             page_all=page_all, method="POST")
    format_output(result, format, columns=["id", "name", "creator", "createdate", "category"])


@doc.group()
def folder():
    """目录 API"""
    pass


@folder.command(name="list")
@click.option("--parent-id", "-p", help="父目录 ID（默认根目录）")
@click.option("--format", "-f", default="json")
def folder_list(parent_id, format):
    """目录列表"""
    client = EcologyClient()
    params = {}
    if parent_id:
        params["parentid"] = parent_id
    result = client.get("/api/doc/folder/list", params)
    format_output(result, format, columns=["id", "name", "parentid", "createdate"])


@folder.command(name="create")
@click.option("--name", "-n", required=True, help="目录名称")
@click.option("--parent-id", "-p", help="父目录 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def folder_create(name, parent_id, format, dry_run):
    """创建目录"""
    if dry_run:
        click.echo(f'POST /api/doc/folder/create {{"name":"{name}"}}')
        return
    client = EcologyClient()
    data = {"name": name}
    if parent_id:
        data["parentid"] = parent_id
    result = client.post("/api/doc/folder/create", data)
    format_output(result, format)


@doc.group()
def attachment():
    """附件 API"""
    pass


@attachment.command(name="upload")
@click.option("--file", "-F", required=True, type=click.Path(exists=True), help="文件路径")
@click.option("--doc-id", "-d", help="关联文档 ID")
@click.option("--format", "-f", default="json")
@click.option("--dry-run", is_flag=True)
def attachment_upload(file, doc_id, format, dry_run):
    """上传附件"""
    if dry_run:
        click.echo(f'POST /api/attachment/upload {{"file":"{file}"}}')
        return
    import os
    client = EcologyClient()
    # 附件上传需要 multipart
    import requests
    from ..config import load_config
    from ..auth import ensure_token

    cfg = load_config()
    token = ensure_token()
    url = f"{cfg['base_url'].rstrip('/')}/api/attachment/upload"

    with open(file, "rb") as f:
        files = {"file": (os.path.basename(file), f)}
        data = {}
        if doc_id:
            data["docid"] = doc_id
        resp = requests.post(url, files=files, data=data,
                             headers={"token": token}, timeout=cfg.get("timeout", 30))
    resp.raise_for_status()
    result = resp.json()
    format_output(result, format)


@attachment.command(name="download")
@click.option("--id", "attachment_id", required=True, help="附件 ID")
@click.option("--output", "-o", required=True, help="保存路径")
def attachment_download(attachment_id, output):
    """下载附件"""
    client = EcologyClient()
    content = client.get(f"/api/attachment/download/{attachment_id}", raw=True)
    with open(output, "wb") as f:
        f.write(content)
    click.echo(f"✓ 已保存到 {output}")


@attachment.command(name="list")
@click.option("--doc-id", "-d", help="文档 ID")
@click.option("--format", "-f", default="json")
def attachment_list(doc_id, format):
    """附件列表"""
    client = EcologyClient()
    params = {}
    if doc_id:
        params["docid"] = doc_id
    result = client.get("/api/attachment/list", params)
    format_output(result, format, columns=["id", "name", "size", "createdate"])
