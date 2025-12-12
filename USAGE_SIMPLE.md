# 快速使用指南 - PDF报告生成 📄

## 🎯 默认行为（推荐）

**现在系统默认生成PDF格式的专业报告！**

```python
from main import ValuationReportSystem

system = ValuationReportSystem()

# 默认生成PDF（最简单）
result = system.generate_report(company="Apple Inc")

# 查看PDF路径
print(f"PDF报告: {result['metadata']['pdf_file']}")
```

**输出**:
- ✅ PDF报告（专业格式，用于分享）
- ✅ Markdown报告（便于编辑）

---

## 📋 三种使用方式

### 方式1: 只生成PDF ⭐️ 推荐

```python
system = ValuationReportSystem()

result = system.generate_report(
    company="Apple Inc",
    keep_markdown=False  # 不保留Markdown
)

# 输出：reports/Apple_Inc_20251107_120000.pdf
```

**优点**: 
- 最简洁
- 只生成最终需要的PDF
- 节省磁盘空间

### 方式2: 生成PDF + 保留Markdown（默认）

```python
system = ValuationReportSystem()

result = system.generate_report(
    company="Apple Inc"
    # 默认生成两种格式
)

# 输出：
# - reports/Apple_Inc_20251107_120000.pdf
# - reports/Apple_Inc_20251107_120000.md
```

**优点**:
- 最灵活
- PDF用于分享
- Markdown用于编辑

### 方式3: 只生成Markdown（特殊需求）

```python
system = ValuationReportSystem()

result = system.generate_report(
    company="Apple Inc",
    generate_pdf=False  # 不生成PDF
)

# 输出：reports/Apple_Inc_20251107_120000.md
```

**使用场景**:
- 需要频繁编辑
- 自定义PDF工具
- 测试阶段

---

## 🚀 快速开始

### 单个公司

```python
from main import ValuationReportSystem

system = ValuationReportSystem()

# 生成报告（默认PDF）
result = system.generate_report("NVIDIA")

if result["status"] == "success":
    print(f"✅ 报告已生成: {result['metadata']['pdf_file']}")
```

### 批量生成

```python
companies = ["Apple Inc", "Microsoft", "Tesla", "NVIDIA"]

for company in companies:
    result = system.generate_report(
        company=company,
        keep_markdown=False  # 只要PDF
    )
    print(f"✅ {company}: {result['metadata']['pdf_file']}")
```

---

## 💡 常见场景

### 场景1: 给客户的正式报告

```python
# 只生成PDF（最专业）
result = system.generate_report(
    company="Apple Inc",
    keep_markdown=False
)

# 发送PDF给客户
pdf_file = result['metadata']['pdf_file']
# send_email(client, pdf_file)
```

### 场景2: 内部分析（需要编辑）

```python
# 保留Markdown便于修改
result = system.generate_report(
    company="Apple Inc",
    # 默认保留两种格式
)

# 可以编辑Markdown
md_file = result['metadata']['saved_file']
# edit_and_revise(md_file)

# 最终分享PDF
pdf_file = result['metadata']['pdf_file']
```

### 场景3: 快速预览

```python
# 只生成Markdown（更快）
result = system.generate_report(
    company="Apple Inc",
    generate_pdf=False
)
```

---

## 📊 格式对比

| 格式 | 专业性 | 编辑性 | 分享便利 | 打印效果 |
|------|--------|--------|----------|----------|
| **PDF** | ⭐⭐⭐⭐⭐ | ⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Markdown** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐ |

---

## 🔧 高级选项

### 自定义所有参数

```python
result = system.generate_report(
    company="Apple Inc",
    analysis_type="valuation",    # 分析类型
    report_type="comprehensive",  # 报告详细度
    save_to_file=True,            # 保存文件
    generate_pdf=True,            # 生成PDF
    keep_markdown=True            # 保留Markdown
)
```

### 只获取内容（不保存）

```python
result = system.generate_report(
    company="Apple Inc",
    save_to_file=False  # 不保存文件
)

# 直接使用内容
report_content = result["report"]
print(report_content)
```

---

## 📝 完整示例

```python
#!/usr/bin/env python3
from main import ValuationReportSystem

def main():
    # 创建系统
    system = ValuationReportSystem()
    
    # 生成报告（默认PDF）
    result = system.generate_report(
        company="Apple Inc",
        keep_markdown=False  # 只要PDF
    )
    
    # 检查结果
    if result["status"] == "success":
        pdf_file = result['metadata']['pdf_file']
        print(f"✅ PDF报告已生成: {pdf_file}")
        print(f"⏱️  耗时: {result['metadata']['elapsed_time']:.2f}秒")
        
        # 可以直接打开PDF
        import os
        os.system(f"open '{pdf_file}'")  # macOS
        # os.system(f"start '{pdf_file}'")  # Windows
    else:
        print(f"❌ 生成失败: {result.get('error')}")

if __name__ == "__main__":
    main()
```

---

## ⚙️ 默认设置说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `generate_pdf` | `True` | 默认生成PDF |
| `keep_markdown` | `True` | 默认保留Markdown |
| `save_to_file` | `True` | 默认保存文件 |

**要改变默认行为，只需设置相应参数即可。**

---

## 🎯 推荐配置

### 对外分享（最推荐）

```python
result = system.generate_report(
    company="Your Company",
    keep_markdown=False  # 只生成PDF
)
```

### 内部使用

```python
result = system.generate_report(
    company="Your Company"
    # 默认：PDF + Markdown
)
```

---

## ❓ 常见问题

**Q: 为什么默认生成PDF？**  
A: PDF格式更专业，便于分享和打印，是商业报告的标准格式。

**Q: 我想要Markdown怎么办？**  
A: 默认会保留Markdown！如果只想要Markdown，设置 `generate_pdf=False`

**Q: PDF生成失败会怎样？**  
A: 系统会自动保留Markdown作为备份，不影响报告内容。

**Q: 能否自定义PDF样式？**  
A: 可以！编辑 `pdf_generator.py` 文件来自定义字体、颜色、布局等。

---

## 🚀 立即开始

```bash
# 方法1: 命令行
python -c "
from main import ValuationReportSystem
system = ValuationReportSystem()
result = system.generate_report('Apple Inc', keep_markdown=False)
print(f'PDF: {result[\"metadata\"][\"pdf_file\"]}')
"

# 方法2: 运行演示
python demo_pdf.py

# 方法3: Web界面
streamlit run web_app.py
```

---

**享受专业的PDF报告！** 📄✨



