"""
配置管理 — OA 地址、应用凭据、Token 缓存
"""

import os
import json
import time
from pathlib import Path
from typing import Optional

import yaml

# 配置目录：~/.ecology-cli/
CONFIG_DIR = Path.home() / ".ecology-cli"
CONFIG_FILE = CONFIG_DIR / "config.yaml"
TOKEN_CACHE = CONFIG_DIR / "token.json"


DEFAULT_CONFIG = {
    "base_url": "",          # OA 地址，如 http://oa.company.com
    "appid": "",             # 应用 AppID
    "appname": "",           # 应用名称
    "secret": "",            # 注册后获取的 secret
    "spk": "",               # 注册后获取的 spk
    "timeout": 30,           # 请求超时（秒）
    "default_userid": "",    # 默认用户 ID（HrmResource 表主键，如 "972"）
    "default_format": "json",
}


def ensure_config_dir():
    """确保配置目录存在"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)


def load_config() -> dict:
    """加载配置文件"""
    if not CONFIG_FILE.exists():
        return dict(DEFAULT_CONFIG)
    with open(CONFIG_FILE, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f) or {}
    # 合并默认值
    merged = dict(DEFAULT_CONFIG)
    merged.update(cfg)
    return merged


def save_config(cfg: dict):
    """保存配置文件"""
    ensure_config_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        yaml.dump(cfg, f, allow_unicode=True, default_flow_style=False)


def get_config_value(key: str, default=None):
    """获取单个配置项"""
    return load_config().get(key, default)


def set_config_value(key: str, value):
    """设置单个配置项"""
    cfg = load_config()
    cfg[key] = value
    save_config(cfg)


# ── Token 缓存 ──────────────────────────────────────────────

def load_token() -> Optional[dict]:
    """加载缓存的 Token"""
    if not TOKEN_CACHE.exists():
        return None
    try:
        with open(TOKEN_CACHE, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 检查是否过期（提前 5 分钟视为过期）
        if data.get("expires_at", 0) - 300 < time.time():
            return None
        return data
    except (json.JSONDecodeError, IOError):
        return None


def save_token(token: str, expires_in: int = 7200):
    """缓存 Token"""
    ensure_config_dir()
    data = {
        "token": token,
        "expires_at": time.time() + expires_in,
        "saved_at": time.time(),
    }
    with open(TOKEN_CACHE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def clear_token():
    """清除 Token 缓存"""
    if TOKEN_CACHE.exists():
        TOKEN_CACHE.unlink()


def get_token() -> Optional[str]:
    """获取有效 Token，如无返回 None"""
    data = load_token()
    if data:
        return data.get("token")
    return None
