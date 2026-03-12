# 🥟 Dumpling AI v2.0

悉尼餃子店 AI 電話訂餐自動化系統 —— 商業規模化版

## 🚀 快速開始

### 環境要求
- Python 3.11+
- PostgreSQL 15+
- Redis 7+

### 安裝依賴
```bash
pip install -r requirements.txt
```

### 配置環境變數
```bash
export DATABASE_URL="postgresql+asyncpg://user:pass@localhost/dumpling"
export REDIS_URL="redis://localhost:6379"
export OPENAI_API_KEY="sk-..."
export NVIDIA_API_KEY="nvapi-..."
```

### 初始化數據庫
```bash
# 運行 Schema
psql -U postgres -d dumpling -f schema.sql
```

### 啟動服務
```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## 📊 系統架構

### 四大核心模塊

| 模塊 | 功能 | 文件 |
|-----|------|-----|
| **Customer CRM** | 客戶管理、會員等級、AI推薦 | `app/services/customer.py` |
| **Supply Chain** | 需求預測、庫存管理、食材優化 | `app/services/prediction.py` |
| **Compliance** | GDPR合規、錄音管理、數據刪除 | `app/services/compliance.py` |
| **Marketing** | 自動營銷、客戶激活、優惠管理 | `app/services/marketing.py` |

### API 端點

| 路徑 | 功能 |
|-----|-----|
| `GET /api/v1/customers/phone/{phone}` | 電話識別客戶 |
| `GET /api/v1/customers/{id}/recommendations` | 個性化推薦 |
| `GET /api/v1/inventory/prediction/daily` | 每日需求預測 |
| `GET /api/v1/inventory/prediction/ingredients` | 食材需求預測 |
| `GET /api/v1/compliance/privacy-policy` | Privacy Policy |
| `POST /api/v1/marketing/campaigns/reactivate` | 激活休眠客戶 |

## 📈 性能指標

- 客戶識別響應: < 50ms
- 預測計算: < 200ms
- API 可用性: 99.9%

## 🔒 合規特性

- ✅ Privacy Act 1988 合規
- ✅ GDPR 數據可攜帶權
- ✅ 48小時錄音自動刪除
- ✅ 客戶數據匿名化

## 📄 文檔

- [技術架構](./dumpling-v2/architecture.md)
- [數據庫設計](./dumpling-v2/schema.sql)
- [API 規格](./dumpling-v2/README.md)

## 🎯 成功指標

- 日訂單量: 30 → 45 (+50%)
- 客單價: $28 → $35 (+25%)
- 客戶留存: 40% → 65% (+25%)
- 食材浪費: 15% → 5% (-10%)

---
Build with FastAPI + PostgreSQL + OpenAI
