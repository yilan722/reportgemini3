#!/usr/bin/env python3
"""
PDF报告生成演示
展示如何直接生成PDF格式的报告
"""
from main import ValuationReportSystem


def demo_pdf_only():
    """演示：只生成PDF，不保留Markdown"""
    print("="*80)
    print("📄 演示：生成PDF报告（不保留Markdown）")
    print("="*80)
    
    system = ValuationReportSystem()
    
    # 示例1：只生成PDF（删除Markdown）
    print("\n【示例1】只生成PDF，不保留Markdown")
    print("-"*80)
    
    result = system.generate_report(
        company="Apple Inc",
        generate_pdf=True,      # 生成PDF
        keep_markdown=False     # 不保留Markdown
    )
    
    if result["status"] == "success":
        pdf_file = result['metadata'].get('pdf_file')
        md_file = result['metadata'].get('saved_file')
        
        print(f"\n✅ 报告生成成功!")
        print(f"   PDF文件: {pdf_file}")
        print(f"   Markdown: {'已删除' if not md_file else md_file}")


def demo_pdf_with_markdown():
    """演示：生成PDF并保留Markdown"""
    print("\n\n" + "="*80)
    print("📄 演示：生成PDF + 保留Markdown（默认行为）")
    print("="*80)
    
    system = ValuationReportSystem()
    
    # 示例2：生成PDF并保留Markdown（默认）
    print("\n【示例2】生成PDF并保留Markdown")
    print("-"*80)
    
    result = system.generate_report(
        company="Microsoft",
        # generate_pdf=True 是默认值，可以不写
        # keep_markdown=True 是默认值，可以不写
    )
    
    if result["status"] == "success":
        pdf_file = result['metadata'].get('pdf_file')
        md_file = result['metadata'].get('saved_file')
        
        print(f"\n✅ 报告生成成功!")
        print(f"   PDF文件: {pdf_file}")
        print(f"   Markdown: {md_file}")
        print(f"\n💡 两种格式都保留：PDF用于分享，Markdown用于编辑")


def demo_markdown_only():
    """演示：只生成Markdown（如果需要）"""
    print("\n\n" + "="*80)
    print("📄 演示：只生成Markdown（不生成PDF）")
    print("="*80)
    
    system = ValuationReportSystem()
    
    # 示例3：只生成Markdown
    print("\n【示例3】只生成Markdown（特殊需求）")
    print("-"*80)
    
    result = system.generate_report(
        company="Tesla",
        generate_pdf=False      # 不生成PDF
    )
    
    if result["status"] == "success":
        pdf_file = result['metadata'].get('pdf_file')
        md_file = result['metadata'].get('saved_file')
        
        print(f"\n✅ 报告生成成功!")
        print(f"   PDF文件: {'未生成' if not pdf_file else pdf_file}")
        print(f"   Markdown: {md_file}")


def main():
    """主函数"""
    print("""
╔════════════════════════════════════════════════════════════════╗
║                 PDF报告生成系统演示                             ║
║                                                                ║
║  🎯 新特性：默认生成PDF格式的专业报告                           ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    print("\n💡 使用说明:")
    print("   1. 默认行为: 生成PDF + Markdown")
    print("   2. 只要PDF: generate_pdf=True, keep_markdown=False")
    print("   3. 只要Markdown: generate_pdf=False")
    print()
    
    # 演示不同的使用方式
    try:
        # 演示1：只生成PDF
        demo_pdf_only()
        
        # 演示2：PDF + Markdown（默认）
        demo_pdf_with_markdown()
        
        # 演示3：只生成Markdown
        demo_markdown_only()
        
        print("\n\n" + "="*80)
        print("🎉 演示完成！")
        print("="*80)
        print("\n📊 推荐使用方式：")
        print("""
from main import ValuationReportSystem

system = ValuationReportSystem()

# 方式1：只要PDF（推荐 - 最简洁）
result = system.generate_report(
    company="Your Company",
    keep_markdown=False  # 只生成PDF
)

# 方式2：PDF + Markdown（默认 - 最灵活）
result = system.generate_report(
    company="Your Company"
    # 默认会生成两种格式
)

# 方式3：只要Markdown（特殊需求）
result = system.generate_report(
    company="Your Company",
    generate_pdf=False  # 只生成Markdown
)
        """)
        
    except Exception as e:
        print(f"\n❌ 演示过程中出现错误: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()



