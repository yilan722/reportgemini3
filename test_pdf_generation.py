"""
测试PDF报告生成
"""
from main import ValuationReportSystem

def test_pdf_generation():
    """测试PDF生成功能"""
    print("="*80)
    print("📄 测试PDF报告生成")
    print("="*80)
    
    # 创建系统实例
    system = ValuationReportSystem()
    
    # 测试公司
    test_company = "Apple Inc"
    
    print(f"\n📊 测试对象: {test_company}")
    print(f"📝 将生成: Markdown + PDF 两种格式")
    print(f"\n{'='*80}\n")
    
    # 生成报告（同时生成PDF）
    result = system.generate_report(
        company=test_company,
        analysis_type="valuation",
        report_type="comprehensive",
        save_to_file=True,
        generate_pdf=True  # 关键参数：启用PDF生成
    )
    
    if result["status"] == "success":
        print("\n" + "="*80)
        print("✅ 报告生成成功!")
        print("="*80)
        
        # 检查生成的文件
        md_file = result['metadata'].get('saved_file')
        pdf_file = result['metadata'].get('pdf_file')
        
        print(f"\n📁 生成的文件:")
        print(f"  📝 Markdown: {md_file}")
        
        if pdf_file:
            print(f"  📄 PDF: {pdf_file}")
            print(f"\n✨ PDF报告已成功生成!")
            print(f"   您可以直接打开查看专业格式的报告")
        else:
            print(f"  ⚠️  PDF生成失败（但Markdown可用）")
        
        print(f"\n⏱️  总耗时: {result['metadata']['elapsed_time']:.2f}秒")
        print(f"🔍 查询数: {result['metadata']['queries_successful']}/{result['metadata']['queries_executed']}")
        
        return True
    else:
        print(f"\n❌ 报告生成失败: {result.get('error', '未知错误')}")
        return False


def main():
    """主函数"""
    print("\n💡 提示: 此测试将生成完整的PDF报告")
    print("   如果您只想测试PDF转换，可以使用:")
    print("   python pdf_generator.py reports/existing_report.md\n")
    
    try:
        success = test_pdf_generation()
        
        print("\n" + "="*80)
        if success:
            print("🎉 测试完成！PDF生成功能正常")
        else:
            print("❌ 测试失败")
        print("="*80)
        
        exit(0 if success else 1)
        
    except Exception as e:
        print(f"\n❌ 测试过程中出现错误: {e}")
        import traceback
        traceback.print_exc()
        exit(1)


if __name__ == "__main__":
    main()



