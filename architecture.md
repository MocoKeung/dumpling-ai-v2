# 餃子店 AI v2.0 完整技術架構設計

> **版本**: v2.0-alpha  
> **文档级别**: 技术实现级（供 Coder 直接使用）  
> **日期**: 2026-03-10  
> **预算目标**: <$100/月

---

## 目录
1. [系统总览](#1-系统总览)
2. [法务合规模块 (Legal Compliance)](#2-法务合规模块-legal-compliance)
3. [客户 CRM 系统 (Customer Intelligence)](#3-客户-crm-系统-customer-intelligence)
4. [供应链预测系统 (Supply Chain AI)](#4-供应链预测系统-supply-chain-ai)
5. [规模化增长系统 (Growth Engine)](#5-规模化增长系统-growth-engine)
6. [技术栈与成本分析](#6-技术栈与成本分析)
7. [部署架构](#7-部署架构)
8. [安全架构](#8-安全架构)
9. [附录](#9-附录)

---

## 1. 系统总览

### 1.1 架构概览图

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              外部接入层                                      │
│  ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐  │
│  │ 电话 VoIP│   │ 微信小程序│   │ Web 前端 │   │ Mobile App│   │ 第三方   │  │
│  │  (Twilio)│   │          │   │ (商家端) │   │  (顾客端) │   │ API      │  │
│  └────┬─────┘   └────┬─────┘   └────┬─────┘   └────┬─────┘   └────┬─────┘  │
│       │              │              │              │              │       │
└───────┼──────────────┼──────────────┼──────────────┼──────────────┼───────┘
        │              │              │              │              │
        └──────────────┴──────────────┴──────────────┴──────────────┘
                                   │
                          ┌────────▼────────┐
                          │   Nginx/WAF     │
                          │  (反向代理/限流) │
                          └────────┬────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        │                          │                          │
┌───────▼────────────┐    ┌────────▼────────┐    ┌──────────▼──────────┐
│                      │    │                   │    │                     │
│  核心業務服務層      │    │   AI 服務層       │    │   數據分析層       │
│  (FastAPI API)       │    │   (GPT-4 +        │    │   (SUPERSET +      │
│                      │    │    Whisper)       │    │    Pandas)         │
│ • Order API          │    │                   │    │                     │
│ • Customer API       │    │ • 電話語音識別    │    │ • 預測模型          │
│ • Inventory API      │    │ • 風險檢測        │    │ • 報表生成          │
│ • Marketing API      │    │ • 智能推薦        │    │ • 業務指標          │
│ • Compliance API     │    │ • 情感分析        │    │ • 留存分析          │
│ • B2B API            │    │                   │    │                     │
│                      │    │                   │    │                     │
└────────┬─────────────┘    └────────┬──────────┘    └──────────┬──────────┘
         │                         │                          │
         └────────────────────────┬┴──────────────────────────┬┘
                                  │                          │
                    ┌─────────────▼──────────────┐    ┌────▼─────────────┐
                    │      數據層                │    │   消息隊列層     │
                    │                            │    │                  │
                    │  ┌────────────────────┐    │    │  ┌────────────┐  │
                    │  │  PostgreSQL 15     │    │    │  │   Redis    │  │
                    │  │  (主數據庫)        │    │    │  │  (緩存/    │  │
                    │  └────────────────────┘    │    │  │   隊列)   │  │
                    │                            │    │  └────────────┘  │
                    │  ┌────────────────────┐    │    │                  │
                    │  │  MinIO / S3        │    │    │                  │
                    │  │  (錄音/文件存儲)    │    │    │                  │
                    │  └────────────────────┘    │    │                  │
                    │                            │    │                  │
                    └────────────────────────────┘    └──────────────────┘
                               │                              │
                ┌──────────────┴──────────────┐              │
                │      外部服務集成層         │              │
                │                            │              │
                │ • Twilio (電話)             │              │
                │ • WeChat Work (企業微信)    │              │
                │ • SendGrid (郵件)           │              │
                │ • n8n (自動化工作流)        │              │
                │ • Google Ads API            │              │
                │ • Stripe (支付)             │              │
                │ • OpenWeatherMap (天氣)     │              │
                └────────────────────────────┘              │
                                                            │
                              ┌─────────────────────────────┘
                              │
                    ┌─────────▼─────────┐
                    │   自動化調度層    │
                    │   (Celery Worker) │
                    │                   │
                    │ • 錄音自動刪除    │
                    │ • 庫存預測任務    │
                    │ • 營銷自動化      │
                    │ • 數據備份        │
                    └───────────────────┘
```

### 1.2 核心概念

| 概念 | 定义 | 数据边界 |
|------|------|----------|
| **Call** | 一次电话呼入/呼出记录 | 48小时后录音自动删除，元数据保留364天 |
| **Order** | 订单实体 | 永久保留关键字段，明细保留3年 |
| **Customer** | 客户画像 | 可匿名化，支持数据导出/删除 |
| **Session** | 单次交互会话 | 30天 Redis TTL |
| **MemberTier** | 会员等级计算快照 | 每日更新，历史归档 |

### 1.3 技术栈决策

| 组件 | 选型 | 理由 | 月成本 |
|------|------|------|--------|
| API 框架 | FastAPI | 异步高性能、自动 OpenAPI 生成、Python 原生 | $0 |
| 数据库 | PostgreSQL 15 | JSONB 支持、复杂查询性能、成熟稳定 | 包含在服务器 |
| 缓存/队列 | Redis 7 | 会话管理、-rate limit、Celery broker | $0 |
| AI 推理 | OpenAI GPT-4o | 不再微调（改为 Prompt Engineering） | ~$50-60 |
| 语音识别 | Whisper API |  accuracy/成本平衡 | ~$10 |
| 电话服务 | Twilio | 完整 IVaaS，澳洲号码支持 | ~$15-20 |
| 语音存储 | MinIO (本地) / S3 | 48小时自动删除策略，账本数据库仅存元数据 | ~$5 |
| 消息推送 | WeChat Work SDK | 澳洲华人市场覆盖率最高 | $0 |
| 自动化 | n8n (自建) | 无工作流数量限制，数据不出境 | $0 |
| 部署 | Docker + Hetzner | ARM 架构性价比最高 | ~$20-25 |
| **总计** | | | **~$100-110** |

> ⚠️ **成本优化提示**: 初期使用 Hetzner ARM VPS (4vCPU/8GB/$6/月)，访问量增长后迁移至美西服务器降低 OpenAI 延迟。

---

## 2. 法务合规模块 (Legal Compliance)

### 2.1 澳洲 Privacy Act 1988 合规架构

#### 2.1.1 合规矩阵 (APP 1-13)

| APP | 要求 | 技术实现 | 状态 |
|-----|------|----------|------|
| **APP 1** | Open & transparent | Privacy Policy 落页 + 每次呼叫 IVR 播报 | ✅ |
| **APP 2** | Anonymity & pseudonymity | 支持 `anonymize_customer()` API | ✅ |
| **APP 3** | Unsolicited collection | 仅收集订单必需信息（姓名、电话、地址） | ✅ |
| **APP 4** | Notification | IVR 自动播放收集声明 | ✅ |
| **APP 5** | Collection of solicited PN | 电话录音单次同意模式 | ✅ |
| **APP 11** | Security | 端到端加密 + 48小时录音删除 | ✅ |
| **APP 12** | Access | `/data-export/:customer_id` API | ✅ |
| **APP 13** | Correction | `/customer/:id/update` 支持修正 | ✅ |

#### 2.1.2 IVR 录音告知机制

```mermaid
sequenceDiagram
    actor Customer
    participant Twilio as Twilio IVR
    participant API as Compliance API
    participant DB as PostgreSQL
    
    Customer->>Twilio: 拨入电话
    Twilio->>API: POST /calls/incoming
    API->>DB: Lookup customer
    API-->>Twilio: Return consent_required flag
    
    alt 首次拨打或未记录同意
        Twilio->>Customer: 播放: "您好，欢迎致电XX饺子店。为确保服务..."
        Twilio->>Customer: "本通话将被录音用于质量监控，继续即表示同意"
        Customer->>Twilio: 按"1"继续 或 挂机
        Twilio->>API: POST /calls/consent/:call_id
        API->>DB: INSERT call_consent_log
    end
    
    Twilio->>Customer: 转接AI接单系统
```

**IVR 语音提示脚本**: [见附录 A.1](#附录)

#### 2.1.3 数据保留策略实现

| 数据类型 | 保留期限 | 实现机制 |
|----------|----------|----------|
| 原始通话录音 | 48小时 | Celery 定时任务 + MinIO lifecycle |
| AI 语音转录 | 90天 | PostgreSQL 分区表，自动归档 |
| 订单数据 | 永久 | 匿名化处理敏感字段 |
| 客户画像 | 直到删除请求 | GDPR 删除支持 |
| 日志数据 | 30天 | 标准输出 + Loki rotation |
| 合规审计日志 | 7年 | 独立表存储，不可删除 |

**录音删除自动化** (`tasks/compliance.py`):

```python
@app.task
def purge_expired_recordings():
    """每6小时执行一次"""
    cutoff = datetime.utcnow() - timedelta(hours=