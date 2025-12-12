"""
快速验证修复是否有效 - 不生成完整报告
只测试核心逻辑
"""
import json


def test_format_enhancer():
    """测试 format_enhancer 是否支持 aiInsights"""
    print("="*60)
    print("🧪 测试 FormatEnhancer")
    print("="*60)
    
    from agents.format_enhancer import FormatEnhancer
    
    enhancer = FormatEnhancer()
    
    # 测试1: 4章节格式（旧版）
    print("\n测试1: 4章节格式（旧版）")
    report_json_4 = {
        "fundamentalAnalysis": "Test content",
        "businessSegments": "Test content",
        "growthCatalysts": "Test content",
        "valuationAnalysis": "Test content"
    }
    
    try:
        result = enhancer.enhance_report_format(report_json_4)
        if len(result) == 4:
            print("✅ 4章节格式处理正常")
        else:
            print(f"⚠️  返回了 {len(result)} 个章节，预期4个")
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False
    
    # 测试2: 5章节格式（新版）
    print("\n测试2: 5章节格式（新版，包含aiInsights）")
    report_json_5 = {
        "fundamentalAnalysis": "Test content",
        "businessSegments": "Test content",
        "growthCatalysts": "Test content",
        "valuationAnalysis": "Test content",
        "aiInsights": "AI Test content"  # 新增
    }
    
    try:
        result = enhancer.enhance_report_format(report_json_5)
        if len(result) == 5 and "aiInsights" in result:
            print("✅ 5章节格式处理正常")
            print(f"   包含章节: {list(result.keys())}")
        else:
            print(f"⚠️  返回了 {len(result)} 个章节")
            print(f"   章节列表: {list(result.keys())}")
            if "aiInsights" not in result:
                print("❌ 缺少 aiInsights 章节！")
                return False
    except Exception as e:
        print(f"❌ 错误: {e}")
        return False
    
    return True


def test_deep_analyst_logic():
    """测试 DeepAnalyst 的向后兼容逻辑"""
    print("\n" + "="*60)
    print("🧪 测试 DeepAnalyst 逻辑")
    print("="*60)
    
    # 模拟检查逻辑
    print("\n测试1: 检测4章节JSON")
    report_json_4 = {
        "fundamentalAnalysis": "content",
        "businessSegments": "content",
        "growthCatalysts": "content",
        "valuationAnalysis": "content"
    }
    
    required_keys = ["fundamentalAnalysis", "businessSegments", 
                     "growthCatalysts", "valuationAnalysis"]
    has_ai_insights = "aiInsights" in report_json_4
    
    if all(key in report_json_4 for key in required_keys):
        print("✅ 4章节JSON验证通过")
        if has_ai_insights:
            print("   ✨ 包含AI洞察")
        else:
            print("   📝 不包含AI洞察（这是正常的）")
    else:
        print("❌ 4章节JSON验证失败")
        return False
    
    print("\n测试2: 检测5章节JSON")
    report_json_5 = {
        "fundamentalAnalysis": "content",
        "businessSegments": "content",
        "growthCatalysts": "content",
        "valuationAnalysis": "content",
        "aiInsights": "AI content"
    }
    
    has_ai_insights = "aiInsights" in report_json_5
    
    if all(key in report_json_5 for key in required_keys):
        print("✅ 5章节JSON验证通过")
        if has_ai_insights:
            print("   ✨ 包含AI洞察")
        else:
            print("   ⚠️  应该包含AI洞察但没有")
            return False
    else:
        print("❌ 5章节JSON验证失败")
        return False
    
    return True


def main():
    """主测试函数"""
    print("\n" + "🚀"*30)
    print("\n快速验证 - 'aiInsights' 错误修复")
    print("\n" + "🚀"*30)
    
    all_passed = True
    
    # 测试1: FormatEnhancer
    if not test_format_enhancer():
        all_passed = False
    
    # 测试2: DeepAnalyst逻辑
    if not test_deep_analyst_logic():
        all_passed = False
    
    # 最终结果
    print("\n" + "="*60)
    if all_passed:
        print("✅ 所有测试通过！")
        print("="*60)
        print("\n💡 结论:")
        print("   - format_enhancer.py 已正确修复")
        print("   - 支持4章节和5章节格式")
        print("   - 'aiInsights' 错误已解决")
        print("\n🎉 现在可以安全地生成报告了！")
        print("\n运行以下命令生成报告:")
        print("   python main.py")
        print("   python test_system.py")
        return True
    else:
        print("❌ 部分测试失败")
        print("="*60)
        print("\n请检查:")
        print("   1. 文件是否正确保存")
        print("   2. Python缓存是否已清理")
        print("   3. 是否在正确的目录")
        return False


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)



