"""
认证模块 — 泛微 Ecology 9 AppID + RSA 加密认证

认证流程（三步）：
  1. 注册许可   POST /api/ec/dev/auth/regist
     Headers: appid, cpk(任意值)
     返回: secret + spk(RSA公钥)
  
  2. 获取Token  POST /api/ec/dev/auth/applytoken
     Headers: appid, secret(RSA加密后), time(有效期秒)
     返回: token
  
  3. 调用业务接口
     Headers: appid, token, userid(RSA加密后)
"""

import time
import base64
import click
import requests
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.serialization import load_der_public_key
from cryptography.hazmat.backends import default_backend

from .config import (
    load_config, save_config, get_token, save_token, clear_token,
    CONFIG_FILE, TOKEN_CACHE,
)


def rsa_encrypt(plaintext: str, spk: str) -> str:
    """
    用泛微系统公钥 (spk) 进行 RSA 加密
    模式: RSA/ECB/PKCS1Padding, 输出 Base64
    """
    spk_bytes = base64.b64decode(spk)
    public_key = load_der_public_key(spk_bytes, backend=default_backend())
    encrypted = public_key.encrypt(
        plaintext.encode('utf-8'),
        padding.PKCS1v15()
    )
    return base64.b64encode(encrypted).decode('utf-8')


def regist_app(base_url: str, appid: str, timeout: int = 30) -> dict:
    """
    第一步：注册许可 — 获取 secret 和 spk
    接口: POST /api/ec/dev/auth/regist
    Headers: appid=许可证号, cpk=异构系统公钥(任意值)
    """
    url = f"{base_url.rstrip('/')}/api/ec/dev/auth/regist"
    resp = requests.post(url, headers={"appid": appid, "cpk": "123"}, timeout=timeout)
    resp.raise_for_status()
    result = resp.json()
    if not result.get("status") and result.get("code") != 0:
        raise RuntimeError(f"注册失败: {result.get('msg', result)}")
    # 注意：泛微返回字段名可能是 "secrit"（拼写错误）或 "secret"
    result["secret"] = result.get("secret") or result.get("secrit")
    return result


def apply_token(base_url: str, appid: str, secret: str, spk: str,
                timeout: int = 30, expires_in: int = 1800) -> dict:
    """
    第二步：获取 Token
    接口: POST /api/ec/dev/auth/applytoken
    Headers: appid=许可证号, secret=RSA加密后的密文, time=有效期(秒)
    """
    encrypted_secret = rsa_encrypt(secret, spk)
    url = f"{base_url.rstrip('/')}/api/ec/dev/auth/applytoken"
    resp = requests.post(url, headers={
        "appid": appid,
        "secret": encrypted_secret,
        "time": str(expires_in),
    }, timeout=timeout)
    resp.raise_for_status()
    result = resp.json()
    if not result.get("token"):
        raise RuntimeError(f"获取 Token 失败: {result}")
    return result


def encrypt_userid(userid: str, spk: str) -> str:
    """
    第三步辅助：加密用户 ID
    userid 需是泛微系统人员主键 (HrmResource.id)
    """
    return rsa_encrypt(userid, spk)


def ensure_token() -> str:
    """确保有有效 Token，如果没有则自动获取"""
    token = get_token()
    if token:
        return token

    cfg = load_config()
    if not cfg.get("base_url") or not cfg.get("appid"):
        raise click.ClickException(
            "未配置 OA 地址或应用凭据。请先运行: ecology-cli config init"
        )

    # 如果没有 secret/spk，先注册
    if not cfg.get("secret") or not cfg.get("spk"):
        click.echo("正在注册应用许可...", err=True)
        result = regist_app(cfg["base_url"], cfg["appid"], cfg.get("timeout", 30))
        cfg["secret"] = result["secret"]
        cfg["spk"] = result["spk"]
        save_config(cfg)

    # 获取 Token
    click.echo("正在获取 Token...", err=True)
    result = apply_token(cfg["base_url"], cfg["appid"],
                         cfg["secret"], cfg["spk"], cfg.get("timeout", 30))
    token = result["token"]
    save_token(token, 1800)
    click.echo(f"Token 已获取，有效期 1800 秒", err=True)
    return token


def refresh_token() -> str:
    """强制刷新 Token"""
    clear_token()
    return ensure_token()


def get_auth_headers(userid: str = None) -> dict:
    """
    获取业务接口调用所需的完整 HTTP Headers
    包含: appid, token, userid(加密后)
    """
    cfg = load_config()
    token = ensure_token()
    headers = {
        "appid": cfg["appid"],
        "token": token,
    }
    if userid and cfg.get("spk"):
        headers["userid"] = encrypt_userid(userid, cfg["spk"])
    return headers


# ── Click 命令 ──────────────────────────────────────────────

@click.group()
def auth():
    """认证管理 — Token 注册、登录、状态查询"""
    pass


@auth.command()
@click.option("--force", is_flag=True, help="强制重新注册")
def login(force):
    """登录 — 注册应用凭据（如需）并获取 Token"""
    cfg = load_config()
    if not cfg.get("base_url") or not cfg.get("appid"):
        raise click.ClickException(
            "未配置 OA 地址或应用凭据。请先运行: ecology-cli config init"
        )

    # 注册应用凭据
    if force or not cfg.get("secret") or not cfg.get("spk"):
        click.echo(f"正在向 {cfg['base_url']} 注册应用 {cfg['appid']}...")
        try:
            result = regist_app(cfg["base_url"], cfg["appid"],
                                cfg.get("timeout", 30))
            cfg["secret"] = result["secret"]
            cfg["spk"] = result["spk"]
            save_config(cfg)
            click.echo("✓ 应用注册成功，已保存 secret 和 spk")
        except Exception as e:
            raise click.ClickException(f"应用注册失败: {e}")

    # 获取 Token
    click.echo("正在获取 Token...")
    try:
        result = apply_token(cfg["base_url"], cfg["appid"],
                             cfg["secret"], cfg["spk"], cfg.get("timeout", 30))
        token = result["token"]
        save_token(token, 1800)
        masked = token[:8] + "..." if len(token) > 8 else token
        click.echo(f"✓ 登录成功！Token: {masked} (有效期 1800s)")
    except Exception as e:
        raise click.ClickException(f"获取 Token 失败: {e}")


@auth.command()
def logout():
    """退出登录 — 清除 Token 缓存"""
    clear_token()
    click.echo("✓ 已退出登录，Token 缓存已清除")


@auth.command()
def status():
    """查看当前登录状态"""
    cfg = load_config()
    if not cfg.get("base_url"):
        click.echo("✗ 未配置 OA 地址")
        return

    click.echo(f"OA 地址: {cfg['base_url']}")
    click.echo(f"AppID: {cfg.get('appid', '未配置')}")

    if cfg.get("secret"):
        click.echo("应用凭据: ✓ 已注册 (secret + spk)")
    else:
        click.echo("应用凭据: ✗ 未注册")
        return

    from .config import load_token
    token_data = load_token()
    if token_data:
        remaining = int(token_data["expires_at"] - time.time())
        if remaining > 0:
            token = token_data["token"]
            masked = token[:8] + "..." if len(token) > 8 else token
            click.echo(f"Token: {masked} (剩余 {remaining}s)")
        else:
            click.echo("Token: 已过期，请重新登录")
    else:
        click.echo("Token: 无有效 Token")


@auth.command()
def refresh():
    """强制刷新 Token"""
    try:
        token = refresh_token()
        masked = token[:8] + "..." if len(token) > 8 else token
        click.echo(f"✓ Token 已刷新: {masked}")
    except Exception as e:
        raise click.ClickException(f"刷新失败: {e}")


@auth.command()
@click.option("--userid", "-u", default="972", help="测试用户 ID")
def test(userid):
    """测试认证链路 — 检查 OA 是否正常响应"""
    cfg = load_config()
    if not cfg.get("base_url"):
        raise click.ClickException("未配置 OA 地址")

    click.echo("=== 认证链路测试 ===\n")

    # Step 1: regist
    click.echo("Step 1: 注册许可...")
    try:
        result = regist_app(cfg["base_url"], cfg["appid"], cfg.get("timeout", 30))
        click.echo(f"  ✓ secret: {result['secret'][:8]}...")
        click.echo(f"  ✓ spk: {result['spk'][:20]}...")
    except Exception as e:
        click.echo(f"  ✗ 失败: {e}")
        return

    # Step 2: applytoken
    click.echo("\nStep 2: 获取 Token...")
    try:
        result2 = apply_token(cfg["base_url"], cfg["appid"],
                              result["secret"], result["spk"], cfg.get("timeout", 30))
        token = result2["token"]
        click.echo(f"  ✓ Token: {token[:8]}...")
    except Exception as e:
        click.echo(f"  ✗ 失败: {e}")
        return

    # Step 3: 调用业务接口
    click.echo(f"\nStep 3: 测试业务接口 (userid={userid})...")
    try:
        enc_userid = encrypt_userid(userid, result["spk"])
        resp = requests.post(
            f"{cfg['base_url'].rstrip('/')}/api/workflow/paService/getToDoWorkflowRequestList",
            headers={
                "appid": cfg["appid"],
                "token": token,
                "userid": enc_userid,
                "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
            },
            data="pageSize=5&pageNo=1",
            cookies={},
            timeout=cfg.get("timeout", 30),
        )
        data = resp.json()
        if isinstance(data, list):
            click.echo(f"  ✅ 接口调用成功！返回 {len(data)} 条待办数据")
            if data:
                first = data[0]
                click.echo(f"  示例: [{first.get('requestId')}] {first.get('requestName')} "
                          f"— {first.get('creatorName')} ({first.get('createTime')})")
        elif isinstance(data, dict) and (data.get("code") == 0 or data.get("status") == True):
            click.echo(f"  ✅ 接口调用成功！")
            click.echo(f"  返回数据: {str(data)[:200]}")
        else:
            msg = data.get("msg", "") if isinstance(data, dict) else str(data)
            if "license" in msg.lower() or "isLicense" in msg:
                click.echo(f"  ⚠ 认证链路正常，但 OA 系统 license 异常")
                click.echo(f"  错误: {msg[:150]}")
                click.echo(f"  建议: 该 userid 可能是管理员账号，license 检查逻辑不同；")
                click.echo(f"        请换一个普通用户 ID 测试，或联系泛微运维检查 license")
            elif "解密错误" in msg:
                click.echo(f"  ⚠ Token 或 userid 加密问题")
                click.echo(f"  错误: {msg[:150]}")
            elif "账号无效" in msg or "账号存在异常" in msg:
                click.echo(f"  ⚠ 账号异常: {msg[:150]}")
                click.echo(f"  建议: 该 userid 可能被冻结/禁用/不存在，请换一个有效用户 ID")
            else:
                click.echo(f"  ⚠ 接口返回: {msg[:150]}")
    except Exception as e:
        click.echo(f"  ✗ 请求失败: {e}")
