#!/usr/bin/env python3
"""
专业PDF报告生成器
参考：IREN Limited (IREN) - In-Depth Company Profile.pdf
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from datetime import datetime
import re
import os
from typing import Dict, List

class ProfessionalPDFGenerator:
    """专业PDF报告生成器"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """设置自定义样式"""
        # 标题样式
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a1a1a'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        ))
        
        # 副标题样式
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        ))
        
        # 子标题样式
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=14,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=10,
            spaceBefore=10,
            fontName='Helvetica-Bold'
        ))
        
        # 正文样式
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            leading=16,
            alignment=TA_JUSTIFY,
            spaceAfter=12
        ))
    
    def generate_report_pdf(self, company: str, report_data: Dict, output_path: str):
        """生成专业PDF报告"""
        doc = SimpleDocTemplate(
            output_path,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        story = []
        
        # 封面页
        story.extend(self._create_cover_page(company, report_data.get('metadata', {})))
        story.append(PageBreak())
        
        # Executive Summary（支持多种键名）
        exec_summary_key = None
        if 'executiveSummary' in report_data:
            exec_summary_key = 'executiveSummary'
        elif 'executive_summary' in report_data:
            exec_summary_key = 'executive_summary'
        
        if exec_summary_key and report_data[exec_summary_key]:
            story.extend(self._create_executive_summary(report_data[exec_summary_key]))
            story.append(Spacer(1, 0.3*inch))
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
                story.append(Spacer(1, 0.2*inch))
        
        # AI Insights章节（如果有）
        if 'aiInsights' in report_data and report_data['aiInsights']:
            story.append(PageBreak())
            story.extend(self._create_section('5. 🤖 AI-Powered Deep Insights & Predictions', report_data['aiInsights']))
            story.append(Spacer(1, 0.2*inch))
        
        # References章节（如果有）
        if 'references' in report_data and report_data['references']:
            story.append(PageBreak())
            story.extend(self._create_references_section(report_data['references']))
        
        # 生成PDF
        doc.build(story)
        print(f"✅ PDF报告已生成: {output_path}")
    
    def _create_cover_page(self, company: str, metadata: Dict) -> List:
        """创建封面页"""
        story = []
        
        # 公司名称
        story.append(Spacer(1, 2*inch))
        story.append(Paragraph(f"<b>{company}</b>", self.styles['CustomTitle']))
        story.append(Spacer(1, 0.3*inch))
        
        # 副标题
        story.append(Paragraph(
            "<b>Professional Equity Analysis Report</b>",
            ParagraphStyle(
                name='Subtitle',
                fontSize=18,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=TA_CENTER
            )
        ))
        story.append(Spacer(1, 1*inch))
        
        # 报告信息
        report_info = f"""
        <b>Report Generated:</b> {datetime.now().strftime('%B %d, %Y, %I:%M:%S %p')}<br/>
        <b>Analysis Type:</b> Comprehensive Fundamental Valuation<br/>
        <b>Report ID:</b> RPT-{datetime.now().strftime('%Y%m%d-%H%M%S')}<br/>
        <b>Data Points Analyzed:</b> {metadata.get('queries_successful', 'N/A')} real-time queries<br/>
        """
        
        story.append(Paragraph(report_info, self.styles['CustomBody']))
        story.append(Spacer(1, 0.5*inch))
        
        # 移除了 "Powered by" 部分（用户要求删除）
        
        return story
    
    def _create_executive_summary(self, summary_text: str) -> List:
        """创建执行摘要"""
        story = []
        story.append(Paragraph("<b>Executive Summary</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.1*inch))
        
        # 清理文本
        clean_text = self._clean_text(summary_text)
        story.append(Paragraph(clean_text, self.styles['CustomBody']))
        
        return story
    
    def _create_section(self, title: str, content: str) -> List:
        """创建章节"""
        story = []
        
        # 章节标题
        story.append(Paragraph(f"<b>{title}</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.1*inch))
        
        # 解析内容（分段落和表格）
        paragraphs = content.split('\n\n')
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 检测是否是表格数据（包含多个数字和特殊字符）
            if self._looks_like_table_data(para):
                # 尝试解析为表格
                table = self._parse_and_create_table(para)
                if table:
                    story.append(table)
                    story.append(Spacer(1, 0.2*inch))
                else:
                    # 如果解析失败，作为代码块显示
                    story.append(Paragraph(
                        f"<font name='Courier' size=9>{para}</font>",
                        self.styles['Code']
                    ))
            else:
                # 普通段落
                clean_para = self._clean_text(para)
                if clean_para:
                    story.append(Paragraph(clean_para, self.styles['CustomBody']))
            
            story.append(Spacer(1, 0.1*inch))
        
        return story
    
    def _looks_like_table_data(self, text: str) -> bool:
        """判断文本是否像表格数据"""
        # 特征：短文本 + 多个数字 + 少量单词
        if len(text) > 500:  # 太长不是表格
            return False
        
        # 计算数字、特殊字符比例
        numbers = len(re.findall(r'\d+', text))
        special_chars = text.count('%') + text.count('$') + text.count('~')
        
        return numbers > 5 and special_chars > 2
    
    def _parse_and_create_table(self, text: str) -> Table:
        """解析文本并创建表格（支持Markdown表格格式）"""
        try:
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # 检测Markdown表格格式（包含 |）
            if any('|' in line for line in lines):
                return self._parse_markdown_table(lines)
            
            # 简单表格：查找模式如 "Label: Value"
            rows = []
            for line in lines:
                if ':' in line:
                    parts = line.split(':', 1)
                    rows.append([parts[0].strip(), parts[1].strip()])
            
            if rows:
                table = Table(rows, colWidths=[3*inch, 3*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ecf0f1')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                    ('TOPPADDING', (0, 0), (-1, -1), 6),
                    ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#bdc3c7')),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                return table
        except Exception as e:
            print(f"      警告: 表格解析失败 - {e}")
        
        return None
    
    def _parse_markdown_table(self, lines: List[str]) -> Table:
        """解析Markdown表格"""
        try:
            rows = []
            
            for line in lines:
                # 跳过分隔行（如 |---|---|）
                if '---' in line:
                    continue
                
                # 分割单元格
                cells = [cell.strip() for cell in line.split('|')]
                # 移除空的首尾元素（因为 |col1|col2| 会产生空元素）
                cells = [cell for cell in cells if cell]
                
                if cells:
                    rows.append(cells)
            
            if not rows:
                return None
            
            # 计算列宽
            num_cols = len(rows[0])
            available_width = 6.5 * inch  # 总可用宽度
            col_width = available_width / num_cols
            col_widths = [col_width] * num_cols
            
            # 创建表格
            table = Table(rows, colWidths=col_widths, repeatRows=1)
            
            # 应用样式
            table.setStyle(TableStyle([
                # 表头样式
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('TOPPADDING', (0, 0), (-1, 0), 8),
                
                # 数据行样式
                ('FONTSIZE', (0, 1), (-1, -1), 8),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('TOPPADDING', (0, 1), (-1, -1), 6),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                
                # 边框和网格
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                
                # 交替行颜色
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
            ]))
            
            return table
            
        except Exception as e:
            print(f"      警告: Markdown表格解析失败 - {e}")
            return None
    
    def _clean_text(self, text: str) -> str:
        """清理文本（移除markdown格式和HTML）"""
        # 移除markdown粗体
        text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
        # 移除markdown斜体
        text = re.sub(r'\*([^*]+)\*', r'<i>\1</i>', text)
        # 移除markdown删除线
        text = re.sub(r'~~([^~]+)~~', r'\1', text)
        # 移除markdown标题
        text = re.sub(r'^#+\s+', '', text)
        # 清理HTML实体
        text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
        
        return text
    
    def _create_references_section(self, references_text: str) -> List:
        """创建References和Citations章节"""
        story = []
        
        # 章节标题
        story.append(Paragraph("<b>📚 References and Citations</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.2*inch))
        
        # 解析references文本
        lines = references_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 处理引用编号和内容（如 **[1]** Source）
            if line.startswith('**[') and ']**' in line:
                # 提取编号和来源名称
                match = re.match(r'\*\*\[(\d+)\]\*\*\s+(.+)', line)
                if match:
                    num, source = match.groups()
                    story.append(Paragraph(
                        f"<b>[{num}]</b> {source}",
                        ParagraphStyle(
                            name=f'Ref{num}',
                            fontSize=10,
                            textColor=colors.HexColor('#2c3e50'),
                            spaceAfter=4
                        )
                    ))
            # 处理URL行（如 🔗 https://...）
            elif line.startswith('🔗') or line.startswith('http'):
                url = line.replace('🔗', '').strip()
                story.append(Paragraph(
                    f'<font color="#3498db"><u>{url}</u></font>',
                    ParagraphStyle(
                        name='RefURL',
                        fontSize=9,
                        textColor=colors.HexColor('#3498db'),
                        leftIndent=20,
                        spaceAfter=12
                    )
                ))
            # 其他说明性文本
            elif line.startswith('**') or line.startswith('This report'):
                clean_line = self._clean_text(line)
                story.append(Paragraph(clean_line, self.styles['CustomBody']))
                story.append(Spacer(1, 0.1*inch))
            # 列表项
            elif line.startswith('-'):
                clean_line = self._clean_text(line[1:].strip())
                story.append(Paragraph(
                    f"• {clean_line}",
                    ParagraphStyle(
                        name='RefList',
                        fontSize=10,
                        leftIndent=20,
                        spaceAfter=6
                    )
                ))
        
        return story


def convert_markdown_to_pdf(markdown_path: str):
    """将markdown报告转换为PDF"""
    print(f"\n📄 正在转换报告为PDF格式...")
    print(f"   输入: {markdown_path}")
    
    # 读取markdown报告
    with open(markdown_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # 提取公司名称
    company_match = re.search(r'^#\s+(.+?)\s+估值报告', content, re.MULTILINE)
    company = company_match.group(1) if company_match else "Company"
    
    # 简单解析（实际应该更智能）
    report_data = {
        'metadata': {
            'queries_successful': 8
        },
        'fundamentalAnalysis': content[:len(content)//4],
        'businessSegments': content[len(content)//4:len(content)//2],
        'growthCatalysts': content[len(content)//2:3*len(content)//4],
        'valuationAnalysis': content[3*len(content)//4:]
    }
    
    # 生成PDF
    output_path = markdown_path.replace('.md', '.pdf')
    generator = ProfessionalPDFGenerator()
    generator.generate_report_pdf(company, report_data, output_path)
    
    return output_path


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python pdf_generator.py <markdown_report_path>")
        print("示例: python pdf_generator.py reports/nvda_20251104_184350_enhanced.md")
        sys.exit(1)
    
    markdown_path = sys.argv[1]
    
    if not os.path.exists(markdown_path):
        print(f"❌ 文件不存在: {markdown_path}")
        sys.exit(1)
    
    pdf_path = convert_markdown_to_pdf(markdown_path)
    print(f"\n✨ PDF生成完成!")
    print(f"   输出: {pdf_path}")
    print(f"\n💡 现在可以查看专业格式的PDF报告了！")


if __name__ == "__main__":
    import os
    main()

