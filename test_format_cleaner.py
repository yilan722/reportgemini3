"""
测试文本格式清理器
验证能否修复格式混乱问题
"""
from agents.text_cleaner import TextCleaner


def test_format_issues():
    """测试常见格式问题的修复"""
    
    print("="*80)
    print("🧪 测试文本格式清理器")
    print("="*80)
    
    # 测试用例
    test_cases = [
        {
            "name": "单个星号导致的斜体问题",
            "input": "200–250M*i*nannualized*A**I*revenuebyDecember2025",
            "expected": "200–250M in annualized AI revenue by December 2025"
        },
        {
            "name": "单位和词语粘连",
            "input": "~170–190*M o f t h e*240.3M total",
            "expected": "~170–190M of the 240.3M total"
        },
        {
            "name": "表格行格式混乱",
            "input": "| Revenue | $382.81*B* | +15.07% |",
            "expected": "| Revenue | $382.81B | +15.07% |"
        },
        {
            "name": "词语粘连（camelCase）",
            "input": "AIrevenueBitcoining profitsByDecember operatingMargin",
            "expected": "AI revenue Bitcoining profits By December operating Margin"
        },
        {
            "name": "数字单位粘连",
            "input": "$200Mof the $9.7Btotal revenueWith 2.9GWof power",
            "expected": "$200M of the $9.7B total revenue With 2.9GW of power"
        },
        {
            "name": "多余的格式标记",
            "input": "The **important** *revenue* of ~~$200M~~ actually **$250M**",
            "expected": "The **important** revenue of $200M actually **$250M**"
        }
    ]
    
    print(f"\n运行 {len(test_cases)} 个测试用例:\n")
    
    passed = 0
    failed = 0
    
    for i, test in enumerate(test_cases, 1):
        print(f"测试 {i}: {test['name']}")
        print(f"  输入:  {test['input']}")
        
        # 清理文本
        cleaned = TextCleaner.clean_markdown_content(test['input'])
        print(f"  输出:  {cleaned}")
        
        # 比较结果（宽松比较，允许一些空格差异）
        cleaned_normalized = ' '.join(cleaned.split())
        expected_normalized = ' '.join(test['expected'].split())
        
        if cleaned_normalized == expected_normalized:
            print(f"  ✅ 通过")
            passed += 1
        else:
            print(f"  ⚠️  差异")
            print(f"  预期:  {test['expected']}")
            failed += 1
        
        print()
    
    # 总结
    print("="*80)
    print(f"测试结果: {passed} 通过, {failed} 失败")
    print("="*80)
    
    # 测试完整段落
    print("\n\n" + "="*80)
    print("🧪 测试完整段落清理")
    print("="*80)
    
    messy_paragraph = """
IREN now operates a dual-engine business model, though financial reporting has not yet bifurcated revenue by segment. Based on
management commentary targeting

200–250M*i*nannualized*A**I*revenuebyDecember2025, Q1FY26*A**I*contributionis*e*stimatedat50–70M, implying
Bitcoin mining still generated ~170–190*M o f t h e*240.3M total. This transitional phase is intentional: mining provides immediate cash
flow to fund AI capex while the GPU fleet scales. The Microsoft contract—valued at $9.7 billion over multiple years—is the cornerstone of
the AI segment, likely structured as committed minimum spend with upside based on utilization.
    """
    
    print("\n原始段落（有格式问题）:")
    print("-" * 80)
    print(messy_paragraph)
    
    cleaned_paragraph = TextCleaner.clean_markdown_content(messy_paragraph)
    
    print("\n\n清理后的段落:")
    print("-" * 80)
    print(cleaned_paragraph)
    
    # 验证质量
    print("\n\n" + "="*80)
    print("📊 文本质量验证")
    print("="*80)
    
    validation_before = TextCleaner.validate_text_quality(messy_paragraph)
    validation_after = TextCleaner.validate_text_quality(cleaned_paragraph)
    
    print("\n清理前:")
    print(f"  单个星号 (*): {validation_before['single_asterisks']}")
    print(f"  单个下划线 (_): {validation_before['single_underscores']}")
    print(f"  发现问题: {validation_before['issue_count']}")
    if validation_before['issues']:
        for issue in validation_before['issues']:
            print(f"    - {issue}")
    
    print("\n清理后:")
    print(f"  单个星号 (*): {validation_after['single_asterisks']}")
    print(f"  单个下划线 (_): {validation_after['single_underscores']}")
    print(f"  发现问题: {validation_after['issue_count']}")
    if validation_after['issues']:
        for issue in validation_after['issues']:
            print(f"    - {issue}")
    
    # 改进统计
    print("\n" + "="*80)
    print("✨ 清理效果")
    print("="*80)
    
    asterisk_reduction = validation_before['single_asterisks'] - validation_after['single_asterisks']
    issue_reduction = validation_before['issue_count'] - validation_after['issue_count']
    
    print(f"\n✅ 移除了 {asterisk_reduction} 个单个星号")
    print(f"✅ 修复了 {issue_reduction} 类格式问题")
    
    if validation_after['issue_count'] == 0:
        print(f"\n🎉 文本格式完美！没有发现任何问题。")
    else:
        print(f"\n⚠️  仍有 {validation_after['issue_count']} 个潜在问题待处理")


def test_table_cleaning():
    """测试表格清理"""
    print("\n\n" + "="*80)
    print("🧪 测试表格格式清理")
    print("="*80)
    
    messy_table = """
| Metric | Q3 2025 | YoY Change |
| --- | --- | --- |
| Revenue | $382.81*B* | +15.07% |
| Net Income | $10.49*B* | -3.99% |
| **Gross Margin** | *14.98%* | ~~+50.51%~~ |
    """
    
    print("\n原始表格（有格式标记）:")
    print(messy_table)
    
    cleaned_table = TextCleaner.clean_markdown_content(messy_table)
    
    print("\n清理后的表格:")
    print(cleaned_table)
    
    # 检查是否还有格式标记
    has_bold = '**' in cleaned_table.split('\n')[3]  # 数据行
    has_italic = '*' in cleaned_table.split('\n')[3] and '**' not in cleaned_table.split('\n')[3]
    has_strike = '~~' in cleaned_table
    
    print(f"\n格式检查:")
    print(f"  {'❌' if has_bold else '✅'} 数据行包含粗体标记: {has_bold}")
    print(f"  {'❌' if has_italic else '✅'} 数据行包含斜体标记: {has_italic}")
    print(f"  {'❌' if has_strike else '✅'} 包含删除线标记: {has_strike}")


if __name__ == "__main__":
    try:
        test_format_issues()
        test_table_cleaning()
        print("\n\n" + "="*80)
        print("✅ 所有测试完成")
        print("="*80)
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)



