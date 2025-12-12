#!/usr/bin/env python3
"""
支持中文的PDF报告生成器
解决reportlab中文显示问题
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from datetime import datetime
import re
import os
from typing import Dict, List


class ChinesePDFGenerator:
    """支持中文的PDF报告生成器"""
    
    def __init__(self):
        self._register_chinese_fonts()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _register_chinese_fonts(self):
        """注册中文字体"""
        try:
            # 方法1: 使用reportlab内置的CID字体（推荐，无需字体文件）
            pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))  # 宋体
            pdfmetrics.registerFont(UnicodeCIDFont('STSongStd-Light'))  # 宋体标准版
            print("✅ 中文字体注册成功（使用CID字体）")
            self.chinese_font = 'STSong-Light'
            self.has_chinese_support = True
        except Exception as e:
            print(f"⚠️  CID字体注册失败: {e}")
            print("  将使用Helvetica（英文字体），中文可能显示为方框")
            self.chinese_font = 'Helvetica'
            self.has_chinese_support = False
    
    def _setup_custom_styles(self):
        """设置自定义样式（支持中文）"""
        
        # 选择字体
        body_font = self.chinese_font if self.has_chinese_support else 'Helvetica'
        heading_font = self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'
        
        # 封面标题
        self.styles.add(ParagraphStyle(
            name='CoverTitle',
            fontSize=24,  # 港股/中文公司用稍小字体
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_CENTER,
            fontName=heading_font,
            spaceAfter=15,
            leading=30
        ))
        
        # 主标题
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=13,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            spaceBefore=10,
            fontName=heading_font,
            leading=18
        ))
        
        # 正文
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=10,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_LEFT,
            spaceAfter=4,
            leading=14,
            fontName=body_font,
            wordWrap='CJK'  # 支持中文换行
        ))
        
        # 代码块
        self.styles.add(ParagraphStyle(
            name='CustomCode',
            fontSize=8,
            textColor=colors.HexColor('#34495e'),
            leftIndent=10,
            spaceAfter=4,
            fontName=body_font
        ))
    
    def generate_report_pdf(self, company: str, report_data: Dict, output_path: str):
        """生成PDF报告"""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=1.5*cm,
            leftMargin=1.5*cm,
            topMargin=1.5*cm,
            bottomMargin=1.5*cm
        )
        
        story = []
        
        # 封面页
        story.extend(self._create_cover_page(company, report_data.get('metadata', {})))
        story.append(PageBreak())
        
        # Executive Summary
        exec_summary_key = 'executiveSummary' if 'executiveSummary' in report_data else 'executive_summary'
        if exec_summary_key in report_data and report_data[exec_summary_key]:
            story.extend(self._create_executive_summary(report_data[exec_summary_key]))
            story.append(Spacer(1, 0.2*inch))
            story.append(PageBreak())
        
        # 四大核心部分
        sections = [
            ('fundamentalAnalysis', '1. Fundamental Analysis'),
            ('businessSegments', '2. Business Segments Analysis'),
            ('growthCatalysts', '3. Growth Catalysts and Strategic Initiatives'),
            ('valuationAnalysis', '4. Valuation Analysis and Investment Recommendation')
        ]
        
        for key, title in sections:
            if key in report_data and report_data[key]:
                story.extend(self._create_section(title, report_data[key]))
                story.append(Spacer(1, 0.15*inch))
        
        # AI Insights
        if 'aiInsights' in report_data and report_data['aiInsights']:
            story.append(PageBreak())
            story.extend(self._create_section('5. AI-Powered Deep Insights & Predictions', report_data['aiInsights']))
        
        # References
        if 'references' in report_data and report_data['references']:
            story.append(PageBreak())
            story.extend(self._create_references_section(report_data['references']))
        
        # 生成PDF
        doc.build(story)
        print(f"✅ PDF报告已生成: {output_path}")
        if not self.has_chinese_support:
            print("⚠️  警告: 中文字体可能无法正确显示")
    
    def _create_cover_page(self, company: str, metadata: Dict) -> List:
        """创建封面页"""
        story = []
        
        # 顶部留白
        story.append(Spacer(1, 2.5*inch))
        
        # 格式化公司名称
        formatted_company = self._format_company_name(company)
        
        # 公司名称
        story.append(Paragraph(
            f"<b>{formatted_company}</b>",
            self.styles['CoverTitle']
        ))
        
        # 副标题
        story.append(Paragraph(
            "Professional Equity Analysis Report",
            ParagraphStyle(
                name='CoverSubtitle',
                fontSize=14,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=TA_CENTER,
                fontName=self.chinese_font if self.has_chinese_support else 'Helvetica'
            )
        ))
        story.append(Spacer(1, 0.3*inch))
        
        # 横线
        story.append(HRFlowable(
            width="100%",
            thickness=3,
            color=colors.HexColor('#34495e')
        ))
        
        story.append(Spacer(1, 3*inch))
        
        # 报告时间
        story.append(Paragraph(
            f"Report Generated: {datetime.now().strftime('%m/%d/%Y, %I:%M:%S %p')}",
            ParagraphStyle(
                name='CoverDate',
                fontSize=10,
                textColor=colors.HexColor('#95a5a6'),
                alignment=TA_RIGHT,
                fontName=self.chinese_font if self.has_chinese_support else 'Helvetica'
            )
        ))
        
        return story
    
    def _format_company_name(self, company: str) -> str:
        """格式化公司名称"""
        # 港股代码
        if re.match(r'^\d{4,5}\.(hk|HK)$', company, re.IGNORECASE):
            return company.upper()
        
        # A股代码
        if re.match(r'^\d{6}\.(sh|sz|SH|SZ)$', company, re.IGNORECASE):
            return company.upper()
        
        # 包含中文，直接返回
        if re.search(r'[\u4e00-\u9fff]', company):
            return company
        
        # 已包含括号格式
        if '(' in company and ')' in company:
            match = re.match(r'(.+?)\s*\(([^)]+)\)', company)
            if match:
                name, ticker = match.groups()
                return f"{name.strip()} ({ticker.strip().upper()})"
            return company
        
        # 其他情况保持原样
        return company
    
    def _create_executive_summary(self, summary_text: str) -> List:
        """创建执行摘要"""
        story = []
        story.append(Paragraph("<b>Executive Summary</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.1*inch))
        
        clean_text = self._clean_text(summary_text)
        story.append(Paragraph(clean_text, self.styles['CustomBody']))
        
        return story
    
    def _create_section(self, title: str, content: str) -> List:
        """创建章节"""
        story = []
        
        # 章节标题
        story.append(Paragraph(f"<b>{title}</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.08*inch))
        
        # 分段处理内容
        paragraphs = content.split('\n\n')
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 检测表格
            if self._looks_like_table(para):
                # 简化处理：跳过表格，只显示文本
                # 因为中文表格在reportlab中很难处理
                clean_para = self._clean_text(para)
                story.append(Paragraph(
                    f"<font size=8>{clean_para[:500]}</font>",
                    self.styles['CustomCode']
                ))
            else:
                # 普通段落
                clean_para = self._clean_text(para)
                if clean_para:
                    story.append(Paragraph(clean_para, self.styles['CustomBody']))
            
            story.append(Spacer(1, 0.06*inch))
        
        return story
    
    def _looks_like_table(self, text: str) -> bool:
        """判断是否是表格"""
        return '|' in text or '||' in text
    
    def _create_references_section(self, references_text: str) -> List:
        """创建References章节"""
        story = []
        
        story.append(Paragraph("<b>References and Citations</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.12*inch))
        
        # 简化处理references
        clean_text = self._clean_text(references_text)
        story.append(Paragraph(clean_text, self.styles['CustomBody']))
        
        return story
    
    def _clean_text(self, text: str) -> str:
        """清理文本"""
        # 移除markdown格式
        text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', text)
        text = re.sub(r'~~([^~]+)~~', r'\1', text)
        text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
        
        # 移除表格标记
        text = re.sub(r'\|', ' ', text)
        
        # 限制长度
        if len(text) > 5000:
            text = text[:5000] + "..."
        
        return text


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python pdf_generator_chinese.py <markdown_report_path>")
        sys.exit(1)
    
    markdown_path = sys.argv[1]
    
    if not os.path.exists(markdown_path):
        print(f"❌ 文件不存在: {markdown_path}")
        sys.exit(1)
    
    # 简单解析
    with open(markdown_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取公司名称
    company_match = re.search(r'^#\s+(.+?)\s+估值报告', content, re.MULTILINE)
    company = company_match.group(1) if company_match else "Company"
    
    report_data = {
        'metadata': {},
        'executiveSummary': content[:1000],  # 简化处理
    }
    
    # 生成PDF
    output_path = markdown_path.replace('.md', '_chinese.pdf')
    generator = ChinesePDFGenerator()
    generator.generate_report_pdf(company, report_data, output_path)
    
    print(f"\n✅ PDF生成完成: {output_path}")


if __name__ == "__main__":
    main()



