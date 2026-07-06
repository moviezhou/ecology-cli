"""
配置管理命令 — 对标 lark-cli config init
"""

import click
from ..config import load_config, save_config, CONFIG_FILE


@click.group()
def config():
    """配置管理 — OA 地址、应用凭据"""
    pass


@config.command()
@click.option("--base-url", prompt="OA 地址", help="泛微 OA 地址 (如 http://oa.company.com)")
@click.option("--appid", prompt="AppID", help="应用 AppID")
@click.option("--appname", prompt="应用名称", default="ecology-cli", help="应用名称")
@click.option("--default-userid", prompt="默认用户ID", default="", help="默认操作用户 ID (HrmResource 主键)")
@click.option("--timeout", default=30, help="请求超时（秒）")
def init(base_url, appid, appname, default_userid, timeout):
    """初始化配置 — 设置 OA 地址和应用凭据"""
    cfg = load_config()
    cfg["base_url"] = base_url.rstrip("/")
    cfg["appid"] = appid
    cfg["appname"] = appname
    cfg["default_userid"] = default_userid
    cfg["timeout"] = timeout
    save_config(cfg)
    click.echo(f"✓ 配置已保存到 {CONFIG_FILE}")
    click.echo(f"  OA 地址: {cfg['base_url']}")
    click.echo(f"  AppID: {cfg['appid']}")
    click.echo(f"  默认用户ID: {cfg.get('default_userid', '未设置')}")
    click.echo(f"\n下一步: ecology-cli auth login")


@config.command()
def show():
    """查看当前配置"""
    cfg = load_config()
    for key, val in cfg.items():
        if key in ("secret", "spk") and val:
            val = val[:6] + "..." if len(val) > 6 else "***"
        click.echo(f"  {key}: {val}")


@config.command()
@click.argument("key")
@click.argument("value")
def set(key, value):
    """设置配置项"""
    cfg = load_config()
    # 尝试转换数字
    if value.isdigit():
        value = int(value)
    cfg[key] = value
    save_config(cfg)
    click.echo(f"✓ {key} = {value}")


@config.command()
def path():
    """显示配置文件路径"""
    click.echo(str(CONFIG_FILE))
