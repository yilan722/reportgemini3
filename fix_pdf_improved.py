#!/usr/bin/env python3
"""
修复PDF生成 - 使用优化的生成器
参考IREN PDF格式
"""

from pdf_generator_improved import ProfessionalPDFGenerator
import re
import os

def extract_sections_from_markdown(md_path):
    """从Markdown文件中提取所有章节"""
    with open(md_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    sections = {}
    
    # 1. 提取Executive Summary
    exec_pattern = r'## Executive Summary\s*\n(.*?)(?=\n##|\Z)'
    match = re.search(exec_pattern, content, re.DOTALL)
    if match:
        sections['executiveSummary'] = match.group(1).strip()
        print(f"✅ Executive Summary: {len(match.group(1))} 字符")
    else:
        sections['executiveSummary'] = ''
        print("❌ Executive Summary: 未找到")
    
    # 2. 提取四大核心部分
    section_patterns = {
        'fundamentalAnalysis': r'## 1\. Fundamental Analysis.*?\n(.*?)(?=\n## 2\.|\Z)',
        'businessSegments': r'## 2\. Business Segments.*?\n(.*?)(?=\n## 3\.|\Z)',
        'growthCatalysts': r'## 3\. Growth Catalysts.*?\n(.*?)(?=\n## 4\.|\Z)',
        'valuationAnalysis': r'## 4\. Valuation Analysis.*?\n(.*?)(?=\n## 5\.|\Z)',
    }
    
    for key, pattern in section_patterns.items():
        match = re.search(pattern, content, re.DOTALL)
        if match:
            sections[key] = match.group(1).strip()
            print(f"✅ {key}: {len(match.group(1))} 字符")
        else:
            sections[key] = ''
            print(f"❌ {key}: 未找到")
    
    # 3. 提取AI Insights（可选）
    ai_pattern = r'## 5\..*?AI.*?\n(.*?)(?=\n## |\Z)'
    match = re.search(ai_pattern, content, re.DOTALL)
    if match:
        sections['aiInsights'] = match.group(1).strip()
        print(f"✅ AI Insights: {len(match.group(1))} 字符")
    else:
        print("⚠️  AI Insights: 未找到（可能是旧报告）")
    
    # 4. 提取References（可选）
    ref_pattern = r'## 📚 References and Citations\s*\n(.*?)(?=\n##|\Z)'
    match = re.search(ref_pattern, content, re.DOTALL)
    if match:
        sections['references'] = match.group(1).strip()
        print(f"✅ References: {len(match.group(1))} 字符")
    else:
        print("⚠️  References: 未找到")
    
    return sections

def regenerate_complete_pdf(md_path):
    """重新生成完整的PDF"""
    print(f"\n{'='*80}")
    print(f"🔧 修复PDF报告 - 包含所有章节")
    print(f"{'='*80}")
    print(f"\n📝 输入文件: {md_path}")
    
    # 提取公司名称
    with open(md_path, 'r', encoding='utf-8') as f:
        first_lines = f.read(500)
    
    company_match = re.search(r'#\s+(.+?)\s+估值报告', first_lines)
    if not company_match:
        company_match = re.search(r'#\s+(.+?)\s+Valuation Report', first_lines)
    company = company_match.group(1).strip() if company_match else "Company"
    print(f"🏢 公司名称: {company}")
    
    # 提取所有章节
    print(f"\n📊 提取报告章节...")
    sections = extract_sections_from_markdown(md_path)
    
    # 文本清理
    from agents.text_cleaner import TextCleaner
    print("🧹 清理文本格式...")
    
    # 构建报告数据（不包含Executive Summary，并清理文本）
    report_data = {
        'metadata': {'queries_successful': 8},
        # 'executiveSummary': sections.get('executiveSummary', ''),  # 已删除
        'fundamentalAnalysis': TextCleaner.clean_markdown_content(sections.get('fundamentalAnalysis', '')),
        'businessSegments': TextCleaner.clean_markdown_content(sections.get('businessSegments', '')),
        'growthCatalysts': TextCleaner.clean_markdown_content(sections.get('growthCatalysts', '')),
        'valuationAnalysis': TextCleaner.clean_markdown_content(sections.get('valuationAnalysis', '')),
    }
    
    # 添加AI Insights（如果有，清理文本）
    if 'aiInsights' in sections and sections['aiInsights']:
        report_data['aiInsights'] = TextCleaner.clean_markdown_content(sections['aiInsights'])
    
    # 添加References（如果有，清理文本）
    if 'references' in sections and sections['references']:
        report_data['references'] = TextCleaner.clean_markdown_content(sections['references'])
    
    # 生成PDF
    pdf_path = md_path.replace('.md', '_improved.pdf')
    print(f"\n📄 生成优化版PDF...")
    
    from pdf_generator import ProfessionalPDFGenerator
    generator = ProfessionalPDFGenerator()
    generator.generate_report_pdf(company, report_data, pdf_path)
    
    print(f"\n{'='*80}")
    print(f"✅ 完整PDF已生成!")
    print(f"{'='*80}")
    print(f"\n📄 输出文件: {pdf_path}")
    print(f"📊 文件大小: {os.path.getsize(pdf_path) / 1024:.1f} KB")
    
    print(f"\n📖 包含的章节:")
    if sections.get('executiveSummary'):
        print(f"  ✅ Executive Summary")
    else:
        print(f"  ❌ Executive Summary (缺失)")
    
    for i, key in enumerate(['fundamentalAnalysis', 'businessSegments', 'growthCatalysts', 'valuationAnalysis'], 1):
        if sections.get(key):
            print(f"  ✅ {i}. {key.replace('Analysis', ' Analysis').title()}")
        else:
            print(f"  ❌ {i}. {key} (缺失)")
    
    if sections.get('aiInsights'):
        print(f"  ✅ 5. AI Insights")
    
    if sections.get('references'):
        print(f"  ✅ 6. References and Citations")
    
    print(f"\n💡 打开PDF查看:")
    print(f"   open '{pdf_path}'")
    
    return pdf_path

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        md_path = sys.argv[1]
    else:
        # 默认处理NVIDIA报告
        md_path = 'reports/nvda_20251108_124315.md'
    
    if not os.path.exists(md_path):
        print(f"❌ 文件不存在: {md_path}")
        sys.exit(1)
    
    regenerate_complete_pdf(md_path)

