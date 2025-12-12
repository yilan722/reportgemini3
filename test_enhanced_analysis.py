"""
测试优化后的深度分析报告生成
验证内容丰富度、推理深度和数据支撑
"""
from main import ValuationReportSystem
import time

def test_enhanced_report():
    """测试增强后的报告生成"""
    print("="*80)
    print("🧪 测试优化后的深度分析报告系统")
    print("="*80)
    
    # 创建系统实例
    system = ValuationReportSystem()
    
    # 测试公司 - 可以根据需要更改
    test_company = "NVIDIA"
    
    print(f"\n📊 测试对象: {test_company}")
    print(f"⏰ 开始时间: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    print("\n预期改进:")
    print("  ✅ 每部分内容从 800-1000 词增加到 1500-2000 词")
    print("  ✅ AI深度洞察从 600-800 词增加到 1000-1500 词")
    print("  ✅ 更多数据支撑和推理逻辑")
    print("  ✅ 每个表格后增加 2-4 段详细解读")
    print("  ✅ 更深入的因果分析和量化影响")
    print("\n" + "="*80)
    
    # 生成报告
    result = system.generate_report(
        company=test_company,
        analysis_type="valuation",
        report_type="comprehensive",
        save_to_file=True
    )
    
    if result["status"] == "success":
        print("\n" + "="*80)
        print("✅ 报告生成成功!")
        print("="*80)
        print(f"\n📁 报告文件: {result['metadata'].get('saved_file', 'N/A')}")
        print(f"⏱️  总耗时: {result['metadata']['elapsed_time']:.2f}秒")
        print(f"🔍 查询数: {result['metadata']['queries_successful']}/{result['metadata']['queries_executed']}")
        
        # 分析报告内容
        report_content = result["report"]
        
        print("\n" + "="*80)
        print("📊 报告内容分析")
        print("="*80)
        
        # 统计各部分
        sections = {
            "基本面分析": "Fundamental Analysis",
            "业务板块分析": "Business Segments",
            "增长催化剂": "Growth Catalysts",
            "估值分析": "Valuation Analysis",
            "AI深度洞察": "AI-Powered Deep Insights"
        }
        
        total_words = len(report_content.split())
        total_tables = report_content.count("|---")
        
        print(f"\n总体统计:")
        print(f"  📝 总字数: {total_words:,} 词")
        print(f"  📊 表格数: {total_tables} 个")
        print(f"  📄 总行数: {len(report_content.split(chr(10))):,} 行")
        
        print(f"\n各部分检查:")
        for section_cn, section_en in sections.items():
            if section_en in report_content:
                # 提取该部分内容
                start_idx = report_content.find(section_en)
                next_section_idx = len(report_content)
                
                # 找到下一个部分的开始位置
                for other_section in sections.values():
                    if other_section != section_en:
                        idx = report_content.find(other_section, start_idx + 1)
                        if idx > start_idx and idx < next_section_idx:
                            next_section_idx = idx
                
                section_content = report_content[start_idx:next_section_idx]
                section_words = len(section_content.split())
                section_tables = section_content.count("|---")
                
                # 检查是否满足要求
                if "AI-Powered" in section_en:
                    expected_words = "1000-1500"
                    expected_tables = 2
                    meets_requirement = 1000 <= section_words <= 2000
                else:
                    expected_words = "1500-2000"
                    expected_tables = 3
                    meets_requirement = 1500 <= section_words <= 2500
                
                status = "✅" if meets_requirement else "⚠️"
                
                print(f"  {status} {section_cn}:")
                print(f"     字数: {section_words:,} 词 (预期: {expected_words})")
                print(f"     表格: {section_tables} 个 (预期: {expected_tables}+)")
            else:
                print(f"  ❌ {section_cn}: 未找到")
        
        print("\n" + "="*80)
        print("📈 内容质量指标")
        print("="*80)
        
        # 检查关键推理词汇
        reasoning_keywords = [
            "because", "due to", "driven by", "led to", "contributed",
            "indicates", "suggests", "implies", "reflects", "demonstrates"
        ]
        reasoning_count = sum(report_content.lower().count(keyword) for keyword in reasoning_keywords)
        
        # 检查数据词汇
        data_keywords = ["%", "$", "billion", "million", "grew", "increased", "decreased", "ratio"]
        data_count = sum(report_content.lower().count(keyword) for keyword in data_keywords)
        
        print(f"\n推理深度:")
        print(f"  🧠 推理词汇出现次数: {reasoning_count}")
        print(f"  📊 数据词汇出现次数: {data_count}")
        
        # 检查表格后的解读
        table_interpretations = 0
        lines = report_content.split('\n')
        for i, line in enumerate(lines):
            if '|---' in line:
                # 检查表格后是否有解读文字
                for j in range(i+1, min(i+10, len(lines))):
                    if lines[j].strip() and not lines[j].startswith('|') and not lines[j].startswith('#'):
                        table_interpretations += 1
                        break
        
        print(f"  📝 表格后有解读的数量: {table_interpretations}/{total_tables}")
        
        print("\n" + "="*80)
        print("✨ 优化效果总结")
        print("="*80)
        
        if total_words > 8000 and reasoning_count > 50 and data_count > 100:
            print("\n✅ 优化成功! 报告内容显著增强:")
            print("   ✓ 内容更加丰富详实")
            print("   ✓ 推理逻辑更加深入")
            print("   ✓ 数据支撑更加充分")
        elif total_words > 6000:
            print("\n⚠️  部分优化生效，但仍有提升空间")
        else:
            print("\n❌ 优化效果不明显，可能需要进一步调整")
        
        print(f"\n💡 提示: 请打开报告文件查看完整内容")
        print(f"   文件路径: {result['metadata'].get('saved_file', 'N/A')}")
        
    else:
        print(f"\n❌ 报告生成失败: {result.get('error', '未知错误')}")
        return False
    
    return True

if __name__ == "__main__":
    try:
        success = test_enhanced_report()
        exit(0 if success else 1)
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        exit(1)



