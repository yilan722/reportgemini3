#!/usr/bin/env python3
"""
专业投资银行级PDF报告生成器
- 完美的文字格式（不过度清理）
- 页码显示
- References完整显示
- 专业排版
"""
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from datetime import datetime
import re
from typing import Dict, List


class ProfessionalPDFGenerator:
    """专业投资银行级PDF报告生成器"""
    
    def __init__(self):
        self._register_chinese_fonts()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _register_chinese_fonts(self):
        """注册中文字体"""
        try:
            pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
            self.chinese_font = 'STSong-Light'
            self.has_chinese_support = True
        except Exception as e:
            self.chinese_font = 'Helvetica'
            self.has_chinese_support = False
    
    def _setup_custom_styles(self):
        """设置专业样式"""
        body_font = self.chinese_font if self.has_chinese_support else 'Helvetica'
        heading_font = self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'
        
        # 封面标题
        self.styles.add(ParagraphStyle(
            name='CoverTitle',
            fontSize=24,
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
            fontSize=14,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=8,
            spaceBefore=12,
            fontName=heading_font,
            leading=20
        ))
        
        # 正文（专业格式）
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=11,
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_LEFT,
            spaceAfter=6,
            leading=16,
            fontName=body_font,
            wordWrap='CJK' if self.has_chinese_support else 'LTR'
        ))
    
    def generate_report_pdf(self, company: str, report_data: Dict, output_path: str):
        """生成专业PDF报告"""
        
        def add_page_number(canvas, doc):
            self._add_page_number(canvas, doc)
        
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,
            rightMargin=2*cm,
            leftMargin=2*cm,
            topMargin=2*cm,
            bottomMargin=2.5*cm,  # 底部留更多空间给页码
            onFirstPage=add_page_number,
            onLaterPages=add_page_number
        )
        
        story = []
        
        # 封面页
        story.extend(self._create_cover_page(company, report_data.get('metadata', {})))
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
                cleaned_title = self._remove_chinese_from_title(title)
                story.extend(self._create_section(cleaned_title, report_data[key]))
                story.append(Spacer(1, 0.2*inch))
        
        # AI Insights
        if 'aiInsights' in report_data and report_data['aiInsights']:
            story.append(PageBreak())
            ai_title = '5. AI-Powered Deep Insights & Predictions'
            cleaned_ai_title = self._remove_chinese_from_title(ai_title)
            story.extend(self._create_section(cleaned_ai_title, report_data['aiInsights']))
            story.append(Spacer(1, 0.2*inch))
        
        # References（重要！）
        if 'references' in report_data and report_data['references']:
            story.append(PageBreak())
            story.extend(self._create_references_section(report_data['references']))
        
        # 生成PDF
        doc.build(story)
        print(f"✅ 专业PDF报告已生成: {output_path}")
    
    def _create_cover_page(self, company: str, metadata: Dict) -> List:
        """创建封面页"""
        story = []
        story.append(Spacer(1, 3*inch))
        
        # 公司名称
        formatted_company = self._format_company_name(company)
        title_font = self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'
        story.append(Paragraph(
            f"<b>{formatted_company}</b>",
            ParagraphStyle(
                name='CoverTitle',
                fontSize=24,
                textColor=colors.HexColor('#2c3e50'),
                alignment=TA_CENTER,
                fontName=title_font,
                leading=30
            )
        ))
        
        # 副标题
        story.append(Paragraph(
            "Professional Equity Analysis Report",
            ParagraphStyle(
                name='CoverSubtitle',
                fontSize=14,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=TA_CENTER,
                fontName=self.chinese_font if self.has_chinese_support else 'Helvetica',
                spaceAfter=30
            )
        ))
        
        story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor('#34495e')))
        story.append(Spacer(1, 3*inch))
        
        # 报告时间
        story.append(Paragraph(
            f"Report Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}",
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
        if re.match(r'^\d{4,5}\.(hk|HK)$', company, re.IGNORECASE):
            return company.upper()
        if re.match(r'^\d{6}\.(sh|sz|SH|SZ)$', company, re.IGNORECASE):
            return company.upper()
        if re.search(r'[\u4e00-\u9fff]', company):
            return company
        if '(' in company and ')' in company:
            match = re.match(r'(.+?)\s*\(([^)]+)\)', company)
            if match:
                name, ticker = match.groups()
                return f"{name.strip()} ({ticker.strip().upper()})"
        return company
    
    def _remove_chinese_from_title(self, title: str) -> str:
        """移除中文标题"""
        if re.search(r'[\u4e00-\u9fff]', title):
            title = re.sub(r'\s*\([^)]*[\u4e00-\u9fff][^)]*\)', '', title)
            title = re.sub(r'[\u4e00-\u9fff]+', '', title)
            title = re.sub(r'\s+', ' ', title).strip()
        return title
    
    def _create_section(self, title: str, content: str) -> List:
        """创建章节"""
        story = []
        
        # 章节标题
        story.append(Paragraph(f"<b>{title}</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.1*inch))
        
        # 处理内容（保守清理）
        paragraphs = content.split('\n\n')
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 检测表格
            if self._looks_like_table(para):
                table = self._parse_and_create_table(para)
                if table:
                    story.append(table)
                    story.append(Spacer(1, 0.15*inch))
                else:
                    # 表格解析失败，作为普通文本显示
                    clean_para = self._clean_text_conservative(para)
                    if clean_para:
                        story.append(Paragraph(clean_para, self.styles['CustomBody']))
            else:
                # 普通段落（保守清理）
                clean_para = self._clean_text_conservative(para)
                if clean_para:
                    story.append(Paragraph(clean_para, self.styles['CustomBody']))
            
            story.append(Spacer(1, 0.08*inch))
        
        return story
    
    def _clean_text_conservative(self, text: str) -> str:
        """保守的文本清理（只修复明显问题，不过度拆分）"""
        # 移除markdown粗体标记（转换为HTML）
        text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'__([^_]+)__', r'<b>\1</b>', text)
        
        # 移除所有 * 和 _（防止斜体）
        text = text.replace('*', '')
        text = text.replace('_', '')
        
        # 只修复明显的粘连问题（保守）
        # 数字+单位粘连
        text = re.sub(r'([0-9.]+)(million|billion|thousand)([a-z])', r'\1 \2 \3', text, flags=re.IGNORECASE)
        text = re.sub(r'([0-9.]+)(million|billion|thousand)\b', r'\1 \2', text, flags=re.IGNORECASE)
        text = re.sub(r'([0-9.]+)([MBK])([a-z])', r'\1 \2 \3', text, flags=re.IGNORECASE)
        
        # Q3/Q4季度标识
        text = re.sub(r'(Q[1-4])([0-9]{4})', r'\1 \2', text)
        text = re.sub(r'(Q[1-4])([a-z])', r'\1 \2', text, flags=re.IGNORECASE)
        
        # 修复被拆分的单词（如 "o f t h e" → "of the"）
        text = re.sub(r'\bo\s+f\s+t\s+h\s+e\b', 'of the', text, flags=re.IGNORECASE)
        text = re.sub(r'\bo\s+f\b', 'of', text, flags=re.IGNORECASE)
        text = re.sub(r'\bt\s+h\s+e\b', 'the', text, flags=re.IGNORECASE)
        text = re.sub(r'\bi\s+n\b', 'in', text, flags=re.IGNORECASE)
        text = re.sub(r'\ba\s+n\s+d\b', 'and', text, flags=re.IGNORECASE)
        
        # 移除markdown标题标记
        text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
        
        # 规范化空格（但不要过度）
        text = re.sub(r'\s{2,}', ' ', text)  # 多个空格变一个
        text = re.sub(r'\n\s*\n\s*\n+', '\n\n', text)  # 多个换行变两个
        
        return text.strip()
    
    def _looks_like_table(self, text: str) -> bool:
        """判断是否是表格"""
        return '|' in text and text.count('|') > 2
    
    def _parse_and_create_table(self, text: str) -> Table:
        """解析并创建表格"""
        try:
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            rows = []
            
            for line in lines:
                if '---' in line or not line.strip():
                    continue
                
                if '|' in line:
                    cells = [cell.strip() for cell in line.split('|')]
                    cells = [cell for cell in cells if cell]
                    
                    if len(cells) > 1:
                        # 保守清理单元格
                        cleaned_cells = []
                        for cell in cells:
                            cell = self._clean_text_conservative(cell)
                            if len(cell) > 80:
                                cell = cell[:77] + '...'
                            cleaned_cells.append(cell)
                        rows.append(cleaned_cells)
            
            if not rows or len(rows) < 2:
                return None
            
            # 统一列数
            num_cols = max(len(row) for row in rows)
            for row in rows:
                while len(row) < num_cols:
                    row.append('')
            
            # 计算列宽
            available_width = 16 * cm
            col_widths = [available_width / num_cols * 0.95] * num_cols
            
            # 创建表格
            table = Table(rows, colWidths=col_widths, repeatRows=1)
            
            # 专业表格样式
            table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 9),
                ('FONTSIZE', (0, 1), (-1, -1), 9),
                ('FONTNAME', (0, 1), (-1, -1), self.chinese_font if self.has_chinese_support else 'Helvetica'),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
                ('LEFTPADDING', (0, 0), (-1, -1), 6),
                ('RIGHTPADDING', (0, 0), (-1, -1), 6),
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                ('WORDWRAP', (0, 0), (-1, -1), 'CJK' if self.has_chinese_support else 'LTR'),
                ('SPLITLONGWORDS', (0, 0), (-1, -1), 1),
                ('LEADING', (0, 0), (-1, -1), 12),
            ]))
            
            return table
        except Exception as e:
            print(f"      警告: 表格解析失败 - {e}")
            return None
    
    def _create_references_section(self, references_text: str) -> List:
        """创建References章节"""
        story = []
        
        story.append(Paragraph("<b>6. References and Citations</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.15*inch))
        
        # 处理references（保守清理）
        lines = references_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 保守清理
            clean_line = self._clean_text_conservative(line)
            if clean_line:
                story.append(Paragraph(clean_line, self.styles['CustomBody']))
                story.append(Spacer(1, 0.04*inch))
        
        return story
    
    def _add_page_number(self, canvas, doc):
        """添加页码"""
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        
        canvas.saveState()
        canvas.setFont('Helvetica', 10)
        canvas.setFillColor(colors.HexColor('#7f8c8d'))
        
        text_width = canvas.stringWidth(text, 'Helvetica', 10)
        page_width = doc.pagesize[0]
        x = (page_width - text_width) / 2
        y = 1*cm
        
        canvas.drawString(x, y, text)
        canvas.restoreState()



