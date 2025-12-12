# 系统架构详解 🏗️

## 整体架构图

```
┌─────────────────────────────────────────────────────────────────┐
│                    ValuationReportSystem                        │
│                        (主控制器)                                │
└────────────────────────┬────────────────────────────────────────┘
                         │
         ┌───────────────┴───────────────┐
         │                               │
         ▼                               ▼
┌─────────────────┐            ┌─────────────────┐
│  API Clients    │            │    Agents       │
│  (接口层)       │            │   (智能层)      │
└─────────────────┘            └─────────────────┘
         │                               │
    ┌────┴────┐                  ┌──────┴──────┐
    │         │                  │      │      │
    ▼         ▼                  ▼      ▼      ▼
┌─────┐  ┌─────┐          ┌─────┐┌─────┐┌─────┐
│Sonar│  │Qwen │          │Query││Info ││Deep │
│     │  │     │          │Plan ││Coll ││Anal │
└─────┘  └─────┘          └─────┘└─────┘└─────┘
```

## 数据流图

```
用户输入
   │
   ▼
┌──────────────────────────────────────────────────────────┐
│ 1. 查询规划阶段 (QueryPlannerAgent)                      │
│    • 输入: 公司名称                                       │
│    • 使用: Qwen3-Max (轻量级, ~500 tokens)               │
│    • 输出: 8个结构化查询                                  │
│    • 策略: JSON格式, 低温度(0.3), 确保精确               │
└──────────────────────────────────────────────────────────┘
   │
   │ [查询列表]
   │
   ▼
┌──────────────────────────────────────────────────────────┐
│ 2. 信息收集阶段 (InformationCollectorAgent)              │
│    • 输入: 8个查询                                        │
│    • 使用: Sonar API (并行执行)                          │
│    • 并发: 5个同时执行                                    │
│    • 输出: 按优先级分类的实时信息                         │
│    • 策略: asyncio并行, 最大化速度                        │
└──────────────────────────────────────────────────────────┘
   │
   │ [分类信息集合]
   │
   ▼
┌──────────────────────────────────────────────────────────┐
│ 3. 深度分析阶段 (DeepAnalystAgent)                       │
│    • 输入: 格式化的全部信息                               │
│    • 使用: Qwen3-Max (深度推理, ~8000 tokens)            │
│    • 输出: 专业估值报告 (Markdown)                        │
│    • 策略: 单次深度推理, 专业提示词, 结构化输出           │
└──────────────────────────────────────────────────────────┘
   │
   │ [Markdown报告]
   │
   ▼
保存到文件 & 返回结果
```

## 模块详解

### 1. API Clients 层

#### SonarClient (Sonar API客户端)

**职责**：
- 封装Perplexity Sonar API调用
- 提供同步和异步搜索接口
- 实现并行批量搜索

**核心方法**：
```python
class SonarClient:
    def search(query: str) -> Dict
        # 单次同步搜索
        
    async def search_async(query: str) -> Dict
        # 单次异步搜索
        
    async def batch_search_async(queries: List[str]) -> List[Dict]
        # 并行批量搜索（核心优化）
        
    def batch_search(queries: List[str]) -> List[Dict]
        # 同步包装的批量搜索
```

**关键特性**：
- ✅ 异步并发（asyncio + aiohttp）
- ✅ Semaphore限流控制
- ✅ 超时和错误处理
- ✅ 返回统一格式

#### QwenClient (Qwen3-Max API客户端)

**职责**：
- 封装Qwen3-Max API调用
- 支持多轮对话和单次提示
- 提供灵活的参数控制

**核心方法**：
```python
class QwenClient:
    def chat(messages: List[Dict], ...) -> Dict
        # 多轮对话
        
    def simple_prompt(prompt: str, ...) -> str
        # 单次提示（便捷方法）
```

**关键特性**：
- ✅ 灵活的温度和token控制
- ✅ 系统提示词支持
- ✅ 使用统计返回
- ✅ 错误处理和重试

### 2. Agents 层

#### QueryPlannerAgent (查询规划Agent)

**职责**：智能查询规划，将分析需求分解为精确的搜索查询

**输入**：
```python
{
    "company": "Apple Inc",
    "analysis_type": "valuation"
}
```

**输出**：
```python
{
    "status": "success",
    "plan": {
        "queries": [
            {
                "query": "Apple Inc Q4 2024 earnings revenue profit",
                "purpose": "最新财务数据",
                "priority": "high"
            },
            # ... 更多查询
        ]
    }
}
```

**优化策略**：
- 🎯 低token消耗（~500）
- 🎯 JSON结构化输出
- 🎯 低温度（0.3）确保精确
- 🎯 备用计划防止失败

#### InformationCollectorAgent (信息收集Agent)

**职责**：并行执行搜索查询，快速收集全面信息

**输入**：QueryPlannerAgent的输出

**输出**：
```python
{
    "status": "success",
    "company": "Apple Inc",
    "results": [
        {
            "query": "...",
            "purpose": "...",
            "priority": "high",
            "content": "...",
            "status": "success"
        },
        # ... 更多结果
    ],
    "success_count": 7,
    "total_queries": 8
}
```

**优化策略**：
- ⚡ 并行执行（5个并发）
- ⚡ 按优先级分类
- ⚡ 格式化输出供分析
- ⚡ 容错处理

#### DeepAnalystAgent (深度分析Agent)

**职责**：综合所有信息，生成专业估值报告

**输入**：格式化的信息文本

**输出**：
```python
{
    "status": "success",
    "company": "Apple Inc",
    "report": "# Apple Inc 估值分析\n\n## 执行摘要\n...",
    "report_type": "comprehensive"
}
```

**优化策略**：
- 📊 专业的系统提示词
- 📊 充足的推理空间（8000 tokens）
- 📊 结构化的Markdown输出
- 📊 单次深度推理（避免多轮）

### 3. 主控制器

#### ValuationReportSystem

**职责**：协调所有组件，提供高层API

**核心方法**：
```python
class ValuationReportSystem:
    def generate_report(company, ...) -> dict
        # 完整报告生成流程
        
    def quick_analysis(company) -> str
        # 快速摘要（低成本）
        
    def compare_companies(companies: list) -> dict
        # 多公司比较分析
```

**工作流程**：
```python
def generate_report(company):
    # 1. 查询规划
    plan = query_planner.generate_search_plan(company)
    
    # 2. 信息收集
    info = information_collector.collect_information(plan)
    
    # 3. 深度分析
    report = deep_analyst.generate_valuation_report(company, info)
    
    # 4. 保存和返回
    save_report(report)
    return report
```

## 配置系统

### config.py 参数说明

```python
# API配置
PERPLEXITY_API_KEY     # Sonar API密钥
PERPLEXITY_API_URL     # Sonar API端点
QWEN_API_KEY           # Qwen API密钥  
QWEN_API_URL           # Qwen API端点

# 模型选择
SONAR_MODEL = "sonar"       # Sonar搜索模型
QWEN_MODEL = "qwen-max"     # Qwen推理模型

# 成本优化
MAX_SONAR_QUERIES = 8            # 每次查询数（↓降低成本）
QUERY_PLANNER_MAX_TOKENS = 500   # 规划token限制
DEEP_ANALYSIS_MAX_TOKENS = 8000  # 分析token限制（↑提高质量）

# 性能优化
MAX_CONCURRENT_SEARCHES = 5      # 并发数（↑提高速度）

# 缓存（未来功能）
ENABLE_CACHE = True              # 是否启用缓存
CACHE_EXPIRY_HOURS = 6           # 缓存过期时间
```

## 错误处理机制

### 分层错误处理

```
1. API层
   ├─ 网络错误 -> 返回error状态
   ├─ 认证错误 -> 抛出异常
   └─ 超时错误 -> 自动重试

2. Agent层
   ├─ 查询规划失败 -> 使用备用计划
   ├─ 部分搜索失败 -> 使用成功的结果
   └─ 分析失败 -> 返回error状态

3. 系统层
   ├─ 验证输入参数
   ├─ 记录详细日志
   └─ 返回明确的错误信息
```

## 扩展点

系统设计了多个扩展点：

### 1. 新的信息源

```python
class CustomDataCollector(InformationCollectorAgent):
    def collect_from_bloomberg(self, query):
        # 集成彭博数据
        pass
```

### 2. 新的分析类型

```python
class ESGAnalyst(DeepAnalystAgent):
    def generate_esg_report(self, company, info):
        # ESG专项分析
        pass
```

### 3. 新的输出格式

```python
class PDFReportGenerator:
    def generate_pdf(self, markdown_report):
        # 转换为PDF
        pass
```

### 4. 缓存层

```python
class CacheManager:
    def get_cached_result(self, query_hash):
        # 从缓存读取
        pass
    
    def save_to_cache(self, query_hash, result):
        # 保存到缓存
        pass
```

## 性能指标

### 典型执行时间

| 阶段 | 耗时 | 占比 |
|------|------|------|
| 查询规划 | 2-5s | 10% |
| 信息收集 | 30-60s | 60% |
| 深度分析 | 20-40s | 30% |
| **总计** | **2-3分钟** | **100%** |

### 资源消耗

| 资源 | 消耗量 |
|------|--------|
| Qwen Tokens | ~8,500 |
| Sonar Queries | 8次 |
| 内存占用 | <100MB |
| 网络带宽 | <5MB |

## 安全考虑

1. **API密钥保护**：存储在config.py，不提交到版本控制
2. **输入验证**：验证用户输入，防止注入
3. **错误信息**：不暴露敏感的内部信息
4. **速率限制**：Semaphore控制并发，避免触发API限流

## 总结

本系统通过**三层架构**实现了：
- ✅ 成本优化（精确查询+并行执行+单次推理）
- ✅ 速度优化（异步并发+批量处理）
- ✅ 质量保证（实时信息+深度推理+专业框架）
- ✅ 易于扩展（模块化设计+清晰接口）

这就是系统能够"优于sonar-deep-research"的架构基础！



