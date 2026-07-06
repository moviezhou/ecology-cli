# Ecology CLI

> 对标飞书 [lark-cli](https://github.com/larksuite/cli) 的泛微 Ecology OA Agent-native CLI 工具

面向 LLM / AI Agent 设计的泛微 Ecology 9 OA 命令行工具，覆盖流程审批、通讯录、考勤、文档、消息通知等核心业务域。

## 特性

- **Agent-Native** — 结构化 JSON 输出、智能默认值、`--dry-run` 预览，LLM 可直接调用
- **三层命令架构** — Shortcuts (`+cmd`) → API Commands → Raw API
- **多业务域** — flow(流程审批) / contact(通讯录) / attendance(考勤) / doc(文档) / msg(消息) / hr(人资)
- **Token 自动管理** — License 认证 + 动态 Token，自动刷新
- **安全可控** — 输入注入防护、最小权限、dry-run 预览

## 安装

```bash
pip install -e .
```

## 快速开始

```bash
# 1. 配置 OA 地址和应用凭据
ecology-cli config init

# 2. 认证登录（获取 Token）
ecology-cli auth login

# 3. 查看待办
ecology-cli flow +pending

# 4. 审批流程
ecology-cli flow +approve --id 12345 --remark "同意"

# 5. 查看通讯录
ecology-cli contact +search --name 张三
```

## 命令体系

### 三层命令

```bash
# Shortcuts — 场景化快捷命令（+ 前缀）
ecology-cli flow +pending
ecology-cli flow +approve --id 12345

# API Commands — 1:1 映射 RESTful 接口
ecology-cli flow request list --status pending
ecology-cli flow request get --id 12345

# Raw API — 兜底调用任意接口
ecology-cli api GET /api/hrm/user/get --params '{"loginid":"zhangsan"}'
ecology-cli api POST /api/workflow/approve --data '{"requestid":"12345"}'
```

### 业务域

| 域 | 命令 | 能力 |
|----|------|------|
| 📋 flow | `ecology-cli flow` | 待办/已办/流程详情/审批/驳回/转办 |
| 👤 contact | `ecology-cli contact` | 用户搜索/部门树/分部列表 |
| 🕐 attendance | `ecology-cli attendance` | 打卡记录/考勤统计/请假/加班 |
| 📄 doc | `ecology-cli doc` | 创建/搜索/附件上传下载 |
| 💬 msg | `ecology-cli msg` | 发送消息/待办提醒/邮件通知 |
| 👥 hr | `ecology-cli hr` | 员工档案/合同/培训/考核 |
| 📅 calendar | `ecology-cli calendar` | 日程管理/会议室预定 |
| 🔧 api | `ecology-cli api` | Raw API 兜底调用 |
| 🔑 auth | `ecology-cli auth` | Token 认证管理 |
| ⚙️ config | `ecology-cli config` | 配置管理 |

### 输出格式

```bash
--format json      # JSON（默认，LLM 友好）
--format table     # 表格（人类友好）
--format csv       # CSV
--format raw       # 原始响应
```

## License

MIT
