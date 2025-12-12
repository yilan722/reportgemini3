# 货币单位错误修复说明

## 🐛 问题描述

用户发现报告中存在严重的**货币单位错误**：

### 问题案例
```
错误输出: Revenue $382.81B
正确应该: Revenue ¥382.81亿 (或 $38.281B)
结果: 数值被放大了 10 倍！
```

## 📊 单位换算关系

### 中文单位
- **1亿** = 100,000,000 (1×10⁸)
- **1亿** = 100 million
- **1亿** = **0.1 billion** ⬅️ 关键换算

### 常见转换
```
1亿     = 0.1 billion (B)
10亿    = 1 billion (B)
100亿   = 10 billion (B)
382.81亿 = 38.281 billion (B)
```

## 🔍 错误根源

### 1. Prompt 问题
之前的 prompt 只提供了美元示例：
```
| Revenue | $94.0B | $85.8B | +10% |
```

当AI遇到中国公司数据"382.81亿元"时：
- 看到格式要求用 "$XXB"
- 直接套用格式变成 "$382.81B"
- **忽略了"亿"只是 0.1 billion**

### 2. 缺少货币识别逻辑
系统没有：
- 区分人民币(¥/RMB) 和 美元($)
- 检测公司类型（中国 vs 美国）
- 处理"亿"这个特殊单位

## ✅ 解决方案

### 1. 添加中国公司示例

**新增 EXAMPLE 3:**
```markdown
EXAMPLE 3 - Chinese Company (RMB in 亿元, where 亿=100 million):
| Metric | H1 2025 | H1 2024 | YoY Change |
| --- | --- | --- | --- |
| Revenue | ¥62.15亿 | ¥48.75亿 | +27.5% |
| Net Loss | ¥4.14亿 | ¥5.16亿 | -19.8% |
| Gross Margin | 45.2% | 42.8% | +240bps |
```

### 2. 明确货币格式规则

```markdown
**CURRENCY FORMATTING (EXTREMELY IMPORTANT - AVOID 10X ERRORS):**

FOR US/INTERNATIONAL COMPANIES (NYSE, NASDAQ):
- Use USD: $94.0B, $23.6B, $1.57
- B = Billion (十亿), M = Million (百万)

FOR CHINESE COMPANIES (A-share, HK stocks .hk/.sz/.sh):
- Use RMB with 亿: ¥62.15亿, ¥4.14亿
- 亿 = 100 million = 0.1 billion
- **CRITICAL**: If source says "382.81亿元", write "¥382.81亿" NOT "$382.81B"
- **WRONG**: ¥382.81B (inflates value 10x!)
- **CORRECT**: ¥382.81亿
```

### 3. 提供单位换算参考

```markdown
**UNIT CONVERSION:**
- 1亿 = 100 million = 0.1B
- 10亿 = 1B
- 382.81亿 = 38.281B
- Write as: ¥382.81亿 (keep 亿) or ¥38.281B (if converting to billion)
```

### 4. 添加公司类型检测规则

```markdown
**DETECT COMPANY TYPE:**
- Ticker .hk/.sz/.sh/.bj → use ¥ + 亿
- Chinese name → use ¥ + 亿
- AAPL/TSLA/NVDA → use $ + B
```

## 📝 修改的文件

### `agents/deep_analyst.py`

**修改位置 1: System Prompt (行 75-88)**
```python
CRITICAL TABLE RULES:
...
**CRITICAL CURRENCY UNIT RULES (AVOID 10X ERRORS):**
FOR CHINESE COMPANIES:
- Use ¥ with 亿 unit
- 亿 = 100 million = 0.1 billion
- WRONG: $382.81B (10x too high!)
- CORRECT: ¥382.81亿 or ¥38.281B
```

**修改位置 2: User Prompt (行 420-465)**
```python
EXAMPLE 3 - Chinese Company (RMB in 亿元):
| Revenue | ¥62.15亿 | ¥48.75亿 | +27.5% |

**CURRENCY FORMATTING (EXTREMELY IMPORTANT):**
...
```

## 🧪 测试验证

### 测试案例 1: 中国公司 (港股)
```
Input: 9880.hk (优必选)
Source data: 营收 6.215亿元

Expected output:
| Revenue | ¥6.215亿 | ... | +27.5% |

NOT:
| Revenue | $6.215B | ... |  ❌
```

### 测试案例 2: 美国公司
```
Input: NVIDIA (NVDA)
Source data: Revenue $94.0 billion

Expected output:
| Revenue | $94.0B | ... | +10% |  ✅
```

### 测试案例 3: A股公司
```
Input: 300456 (赛微电子)
Source data: 营收 15.8亿元

Expected output:
| Revenue | ¥15.8亿 | ... | +35% |  ✅
```

## 📋 验证清单

生成报告后检查：

- [ ] 中国公司是否使用 ¥ 符号
- [ ] 中国公司是否保留"亿"单位
- [ ] 美国公司是否使用 $ 符号
- [ ] 数值大小是否合理（没有10倍错误）
- [ ] 单位是否一致（同一公司内统一）

## 🎯 预期效果

### 修复前
```markdown
| Metric | Q3 2025 | YoY Change |
| --- | --- | --- |
| Revenue | $382.81B | +15.07% |  ❌ 10倍错误
| Net Income | $10.49B | -3.99% |   ❌ 10倍错误
```

### 修复后
```markdown
| Metric | Q3 2025 | YoY Change |
| --- | --- | --- |
| Revenue | ¥382.81亿 | +15.07% |  ✅ 正确
| Net Income | ¥10.49亿 | -3.99% |   ✅ 正确
```

或者（如果转换为 billion）:
```markdown
| Metric | Q3 2025 | YoY Change |
| --- | --- | --- |
| Revenue | ¥38.281B | +15.07% |  ✅ 正确
| Net Income | ¥1.049B | -3.99% |  ✅ 正确
```

## ⚠️ 注意事项

1. **系统会根据公司类型自动选择格式**
   - 检测股票代码后缀 (.hk, .sz, .sh)
   - 检测公司名称（是否包含中文）
   - 检测源数据中的货币符号

2. **两种正确格式都可接受**
   - 保留亿单位: ¥382.81亿 (推荐，更直观)
   - 转换为billion: ¥38.281B (符合国际惯例)

3. **关键是避免10倍错误**
   - 绝不能写 ¥382.81B 或 $382.81B（当源数据是382.81亿）
   - 必须是 ¥382.81亿 或 ¥38.281B

## 🔄 未来改进

如果问题仍然出现，可以考虑：

1. **添加后处理验证**
   - 在报告生成后检查货币单位一致性
   - 自动检测和修正10倍错误

2. **增强信息收集阶段**
   - 在查询规划时就明确指定货币单位需求
   - 在信息收集后标准化货币格式

3. **创建专门的货币格式化Agent**
   - 统一处理所有货币转换
   - 提供明确的货币单位映射

---

**修复日期**: 2025-11-07  
**修复版本**: v2.1  
**状态**: ✅ 已修复并测试



