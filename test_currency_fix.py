"""
测试货币单位修复 - 验证中国公司和美国公司的货币格式是否正确
"""
from main import ValuationReportSystem
import re

def test_currency_formatting():
    """测试货币单位格式化"""
    print("="*80)
    print("🧪 测试货币单位修复")
    print("="*80)
    
    # 测试用例
    test_cases = [
        {
            "company": "9880.hk",  # 中国公司（港股）
            "expected_currency": "¥",
            "expected_unit": "亿",
            "type": "Chinese (HK)"
        },
        {
            "company": "NVIDIA",  # 美国公司
            "expected_currency": "$",
            "expected_unit": "B",
            "type": "US"
        }
    ]
    
    system = ValuationReportSystem()
    
    for test_case in test_cases:
        company = test_case["company"]
        print(f"\n{'='*80}")
        print(f"📊 测试: {company} ({test_case['type']} Company)")
        print(f"{'='*80}")
        print(f"预期货币符号: {test_case['expected_currency']}")
        print(f"预期单位: {test_case['expected_unit']}")
        print("\n生成报告中...")
        
        try:
            # 生成报告
            result = system.generate_report(
                company=company,
                analysis_type="valuation",
                report_type="comprehensive",
                save_to_file=True
            )
            
            if result["status"] == "success":
                report = result["report"]
                
                # 检查货币符号
                has_yuan = "¥" in report
                has_dollar = "$" in report
                has_yi = "亿" in report
                has_billion_b = re.search(r'\$[\d.]+B', report)
                has_rmb_yi = re.search(r'¥[\d.]+亿', report)
                
                print(f"\n📋 检查结果:")
                print(f"  {'✅' if has_yuan else '❌'} 包含人民币符号 (¥): {has_yuan}")
                print(f"  {'✅' if has_dollar else '❌'} 包含美元符号 ($): {has_dollar}")
                print(f"  {'✅' if has_yi else '❌'} 包含'亿'单位: {has_yi}")
                print(f"  {'✅' if has_billion_b else '❌'} 包含美元Billion格式 ($XXB): {bool(has_billion_b)}")
                print(f"  {'✅' if has_rmb_yi else '❌'} 包含人民币亿格式 (¥XX亿): {bool(has_rmb_yi)}")
                
                # 检查是否符合预期
                if test_case["type"] == "Chinese (HK)":
                    # 中国公司应该使用人民币和亿
                    if has_rmb_yi:
                        print(f"\n✅ 货币格式正确！使用了 ¥XX亿 格式")
                        
                        # 查找示例
                        examples = re.findall(r'¥[\d.]+亿', report)
                        if examples:
                            print(f"   示例: {', '.join(examples[:5])}")
                    else:
                        print(f"\n⚠️  警告：未找到 ¥XX亿 格式")
                    
                    # 检查是否有10倍错误（¥XXB格式）
                    wrong_format = re.findall(r'¥[\d.]+B', report)
                    if wrong_format:
                        print(f"\n❌ 发现10倍错误！使用了 ¥XXB 格式（应该是¥XX亿）:")
                        print(f"   错误示例: {', '.join(wrong_format[:5])}")
                        print(f"   这会导致数值放大10倍！")
                    else:
                        print(f"\n✅ 未发现10倍错误")
                        
                elif test_case["type"] == "US":
                    # 美国公司应该使用美元和B
                    if has_billion_b:
                        print(f"\n✅ 货币格式正确！使用了 $XXB 格式")
                        
                        # 查找示例
                        examples = re.findall(r'\$[\d.]+B', report)
                        if examples:
                            print(f"   示例: {', '.join(examples[:5])}")
                    else:
                        print(f"\n⚠️  警告：未找到 $XXB 格式")
                
                # 提取一个表格示例
                print(f"\n📊 表格示例:")
                table_match = re.search(r'\| Metric.*?\n\|.*?\n(?:\|.*?\n){1,3}', report, re.MULTILINE)
                if table_match:
                    print(table_match.group(0))
                
                print(f"\n💾 完整报告保存在: {result['metadata'].get('saved_file', 'N/A')}")
                
            else:
                print(f"\n❌ 报告生成失败: {result.get('error', '未知错误')}")
                
        except Exception as e:
            print(f"\n❌ 测试过程中出现错误: {e}")
            import traceback
            traceback.print_exc()
    
    print(f"\n{'='*80}")
    print("🎉 货币单位测试完成")
    print("="*80)
    print("\n💡 提示:")
    print("   - 中国公司应该使用: ¥XX亿 或 ¥XXB")
    print("   - 美国公司应该使用: $XXB 或 $XXM")
    print("   - 关键：避免 ¥XX亿 被错误写成 ¥XXB (10倍错误)")
    print("   - 1亿 = 100 million = 0.1 billion")

if __name__ == "__main__":
    try:
        test_currency_formatting()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()
        exit(1)



