#!/usr/bin/env python3
"""
快速测试PDF生成
"""
from main import ValuationReportSystem
import os

def test_pdf():
    print("="*80)
    print("📄 快速测试 - PDF报告生成")
    print("="*80)
    
    system = ValuationReportSystem()
    
    # 测试1: 生成PDF + Markdown（默认）
    print("\n【测试1】生成 PDF + Markdown（默认行为）")
    print("-"*80)
    
    result = system.generate_report(
        company="Apple Inc",
        # generate_pdf=True 是默认值
        # keep_markdown=True 是默认值
    )
    
    if result["status"] == "success":
        md_file = result['metadata'].get('saved_file')
        pdf_file = result['metadata'].get('pdf_file')
        
        print(f"\n✅ 报告生成成功!")
        
        # 检查文件是否存在
        if md_file:
            exists = os.path.exists(md_file)
            size = os.path.getsize(md_file) if exists else 0
            print(f"\n📝 Markdown文件:")
            print(f"   路径: {md_file}")
            print(f"   存在: {'✅' if exists else '❌'}")
            print(f"   大小: {size:,} bytes")
        
        if pdf_file:
            exists = os.path.exists(pdf_file)
            size = os.path.getsize(pdf_file) if exists else 0
            print(f"\n📄 PDF文件:")
            print(f"   路径: {pdf_file}")
            print(f"   存在: {'✅' if exists else '❌'}")
            print(f"   大小: {size:,} bytes")
            
            if exists:
                print(f"\n🎉 PDF生成成功！")
                print(f"\n💡 您可以打开PDF文件:")
                print(f"   macOS: open '{pdf_file}'")
                print(f"   或直接在Finder中找到该文件")
            else:
                print(f"\n❌ PDF文件不存在，可能生成失败")
        else:
            print(f"\n⚠️  没有生成PDF文件")
        
        # 列出reports目录中的PDF文件
        print(f"\n📂 reports目录中的PDF文件:")
        pdf_files = [f for f in os.listdir('reports') if f.endswith('.pdf')]
        if pdf_files:
            for i, f in enumerate(pdf_files[-5:], 1):  # 显示最后5个
                fpath = os.path.join('reports', f)
                size = os.path.getsize(fpath)
                print(f"   {i}. {f} ({size:,} bytes)")
        else:
            print(f"   ⚠️  未找到PDF文件")
        
        return True
    else:
        print(f"\n❌ 报告生成失败: {result.get('error')}")
        return False

if __name__ == "__main__":
    try:
        test_pdf()
    except Exception as e:
        print(f"\n❌ 测试失败: {e}")
        import traceback
        traceback.print_exc()



