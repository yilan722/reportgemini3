#!/usr/bin/env python3
"""
优化的专业PDF报告生成器
参考：IREN Limited (IREN) - In-Depth Company Profile.pdf

主要改进：
1. 使用A4页面（595x842pt）而不是Letter
2. 更小的字体（10pt正文，8pt表格）
3. 更紧凑的边距（1.5cm）
4. 改进的表格自适应布局（避免文字超出）
5. 左对齐而不是两端对齐（避免单词间距过大）
"""
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm, mm
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY, TA_RIGHT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, HRFlowable
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.cidfonts import UnicodeCIDFont
from datetime import datetime
import re
import os
from typing import Dict, List


class ProfessionalPDFGenerator:
    """专业PDF报告生成器 - 优化版（支持中文）"""
    
    def __init__(self):
        self._register_chinese_fonts()
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _register_chinese_fonts(self):
        """注册中文字体"""
        try:
            # 使用reportlab内置的CID字体（支持中文）
            pdfmetrics.registerFont(UnicodeCIDFont('STSong-Light'))
            print("✅ 中文字体已注册")
            self.chinese_font = 'STSong-Light'
            self.has_chinese_support = True
        except Exception as e:
            print(f"⚠️  中文字体注册失败: {e}")
            print("  将使用Helvetica，中文可能显示为方框")
            self.chinese_font = 'Helvetica'
            self.has_chinese_support = False
    
    def _setup_custom_styles(self):
        """设置优化的自定义样式（参考IREN PDF + 中文支持）"""
        
        # 选择字体
        body_font = self.chinese_font if self.has_chinese_support else 'Helvetica'
        heading_font = self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'
        
        # 封面标题（参考PDF使用18pt）
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=18,  # 参考PDF使用18pt
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=20,
            spaceBefore=10,
            alignment=TA_CENTER,
            fontName=heading_font
        ))
        
        # 主标题（参考PDF使用13.5pt）
        self.styles.add(ParagraphStyle(
            name='CustomHeading1',
            parent=self.styles['Heading1'],
            fontSize=13,  # 参考PDF使用13.5pt
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            spaceBefore=10,
            fontName=heading_font
        ))
        
        # 二级标题
        self.styles.add(ParagraphStyle(
            name='CustomHeading2',
            parent=self.styles['Heading2'],
            fontSize=11,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=4,
            spaceBefore=8,
            fontName=heading_font
        ))
        
        # 正文（参考PDF使用10-12pt，我们用10pt，支持中文）
        self.styles.add(ParagraphStyle(
            name='CustomBody',
            parent=self.styles['BodyText'],
            fontSize=10,  # 从11降到10
            textColor=colors.HexColor('#2c3e50'),
            alignment=TA_LEFT,  # 左对齐，避免两端对齐导致的单词间距问题
            spaceAfter=4,
            leading=13,  # 行间距
            fontName=body_font,
            wordWrap='CJK'  # 支持中日韩文字换行
        ))
        
        # 代码/数据块（使用不同的名字避免冲突，支持中文）
        self.styles.add(ParagraphStyle(
            name='CustomCode',
            parent=self.styles['Code'],
            fontSize=8,
            textColor=colors.HexColor('#34495e'),
            leftIndent=10,
            spaceAfter=4,
            fontName=body_font  # 使用支持中文的字体
        ))
    
    def generate_report_pdf(self, company: str, report_data: Dict, output_path: str):
        """生成专业格式的PDF报告"""
        
        # 使用A4页面（595x842pt，参考PDF的标准）
        # 更紧凑的边距（参考PDF左边距约24pt，我们用1.5cm=42pt）
        # 创建页码回调函数
        def add_page_number(canvas, doc):
            self._add_page_number(canvas, doc)
        
        doc = SimpleDocTemplate(
            output_path,
            pagesize=A4,  # 使用A4而不是Letter
            rightMargin=1.5*cm,
            leftMargin=1.5*cm,
            topMargin=1.5*cm,
            bottomMargin=1.5*cm,
            onFirstPage=add_page_number,
            onLaterPages=add_page_number
        )
        
        story = []
        
        # 封面页
        story.extend(self._create_cover_page(company, report_data.get('metadata', {})))
        story.append(PageBreak())
        
        # Executive Summary - 已删除（用户要求）
        # exec_summary_key = None
        # if 'executiveSummary' in report_data:
        #     exec_summary_key = 'executiveSummary'
        # elif 'executive_summary' in report_data:
        #     exec_summary_key = 'executive_summary'
        # 
        # if exec_summary_key and report_data[exec_summary_key]:
        #     story.extend(self._create_executive_summary(report_data[exec_summary_key]))
        #     story.append(Spacer(1, 0.2*inch))
        #     story.append(PageBreak())
        
        # 四大核心部分（清理标题中的中文）
        sections = [
            ('fundamentalAnalysis', '1. Fundamental Analysis'),
            ('businessSegments', '2. Business Segments Analysis'),
            ('growthCatalysts', '3. Growth Catalysts and Strategic Initiatives'),
            ('valuationAnalysis', '4. Valuation Analysis and Investment Recommendation')
        ]
        
        for key, title in sections:
            if key in report_data and report_data[key]:
                # 清理标题：移除中文部分
                cleaned_title = self._remove_chinese_from_title(title)
                story.extend(self._create_section(cleaned_title, report_data[key]))
                story.append(Spacer(1, 0.15*inch))
        
        # AI Insights章节（如果有）
        if 'aiInsights' in report_data and report_data['aiInsights']:
            story.append(PageBreak())
            # 清理标题：移除中文部分
            ai_title = '5. 🤖 AI-Powered Deep Insights & Predictions'
            cleaned_ai_title = self._remove_chinese_from_title(ai_title)
            story.extend(self._create_section(cleaned_ai_title, report_data['aiInsights']))
            story.append(Spacer(1, 0.15*inch))
        
        # References章节（如果有）
        if 'references' in report_data and report_data['references']:
            story.append(PageBreak())
            story.extend(self._create_references_section(report_data['references']))
        
        # 生成PDF
        doc.build(story)
        print(f"✅ 优化版PDF报告已生成: {output_path}")
    
    def _create_cover_page(self, company: str, metadata: Dict) -> List:
        """创建封面页（参考IREN格式 - 极简风格）"""
        story = []
        
        # 顶部留白
        story.append(Spacer(1, 2.5*inch))
        
        # 格式化公司名称：公司全称 (TICKER)
        formatted_company = self._format_company_name(company)
        
        # 公司名称（大标题，支持中文）
        title_font = self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'
        story.append(Paragraph(
            f"<b>{formatted_company}</b>",
            ParagraphStyle(
                name='CoverTitle',
                fontSize=28,  # 更大的标题
                textColor=colors.HexColor('#2c3e50'),
                alignment=TA_CENTER,
                fontName=title_font,
                spaceAfter=15,
                leading=36  # 增加行高以适应中文
            )
        ))
        
        # 副标题（支持中文）
        subtitle_font = self.chinese_font if self.has_chinese_support else 'Helvetica'
        story.append(Paragraph(
            "Professional Equity Analysis Report",
            ParagraphStyle(
                name='CoverSubtitle',
                fontSize=16,
                textColor=colors.HexColor('#7f8c8d'),
                alignment=TA_CENTER,
                fontName=subtitle_font,
                spaceAfter=30
            )
        ))
        
        # 分隔线（参考IREN的蓝色横线）
        from reportlab.platypus import HRFlowable
        story.append(HRFlowable(
            width="100%",
            thickness=3,
            color=colors.HexColor('#34495e'),
            spaceAfter=0,
            spaceBefore=0
        ))
        
        # 底部空白（报告生成时间会显示在右下角）
        story.append(Spacer(1, 3*inch))
        
        # 报告生成时间（右对齐，小字体，支持中文）
        date_font = self.chinese_font if self.has_chinese_support else 'Helvetica'
        story.append(Paragraph(
            f"Report Generated: {datetime.now().strftime('%m/%d/%Y, %I:%M:%S %p')}",
            ParagraphStyle(
                name='CoverDate',
                fontSize=10,
                textColor=colors.HexColor('#95a5a6'),
                alignment=TA_RIGHT,
                fontName=date_font
            )
        ))
        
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
        
        # 清理标题：移除中文标题（如果报告是英文的）
        # 例如: "5. AI-Powered Deep Insights & Predictions (AI深度洞察与预测)" 
        #      → "5. AI-Powered Deep Insights & Predictions"
        cleaned_title = self._remove_chinese_from_title(title)
        
        # 章节标题
        story.append(Paragraph(f"<b>{cleaned_title}</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.08*inch))
        
        # 解析内容（分段落和表格）
        paragraphs = content.split('\n\n')
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 检测是否是表格数据（包含Markdown表格标记）
            if self._looks_like_table_data(para):
                # 尝试解析为表格
                table = self._parse_and_create_table(para)
                if table:
                    story.append(table)
                    story.append(Spacer(1, 0.12*inch))
                else:
                    # 如果解析失败，作为代码块显示
                    story.append(Paragraph(
                        f"<font name='Courier' size=8>{para[:500]}</font>",  # 限制长度
                        self.styles['CustomCode']
                    ))
            else:
                # 普通段落
                clean_para = self._clean_text(para)
                if clean_para:
                    # 分段处理长段落（避免单个段落过长）
                    if len(clean_para) > 2000:
                        # 分成多个小段
                        chunks = self._split_long_text(clean_para, 2000)
                        for chunk in chunks:
                            story.append(Paragraph(chunk, self.styles['CustomBody']))
                            story.append(Spacer(1, 0.04*inch))
                    else:
                        story.append(Paragraph(clean_para, self.styles['CustomBody']))
            
            story.append(Spacer(1, 0.06*inch))
        
        return story
    
    def _looks_like_table_data(self, text: str) -> bool:
        """判断文本是否像表格数据（改进版）"""
        # 检测Markdown表格（包含 | ）
        if '|' in text and text.count('|') > 2:
            return True
        
        # 检测类似表格的模式（用 | 或 || 分隔）
        if '||' in text:
            return True
        
        # 检测包含表格关键词的数据行
        table_keywords = ['Risk Factor', 'Strategic Initiative', 'Competitive Positioning', 
                         'Revenue', 'Metric', 'Status', 'Probability', 'Impact']
        if any(keyword in text for keyword in table_keywords):
            # 如果包含关键词且行数较少（通常是表格）
            lines = text.split('\n')
            if len(lines) <= 10 and ('|' in text or text.count(':') > 2):
                return True
        
        # 检测数据密集型文本
        if len(text) < 1000:  # 表格通常比较紧凑
            numbers = len(re.findall(r'\d+', text))
            special_chars = text.count('%') + text.count('$') + text.count('~') + text.count('(') + text.count(')')
            pipes = text.count('|')
            
            # 如果有很多特殊字符或管道符，可能是表格
            if pipes > 4 or (numbers > 5 and special_chars > 3):
                return True
        
        return False
    
    def _parse_and_create_table(self, text: str) -> Table:
        """解析文本并创建表格（优化版）"""
        try:
            lines = [line.strip() for line in text.split('\n') if line.strip()]
            
            # 检测Markdown表格格式（包含 |）
            if any('|' in line for line in lines):
                return self._parse_markdown_table_improved(lines)
            
            # 简单表格：查找模式如 "Label: Value"
            rows = []
            for line in lines:
                if ':' in line:
                    parts = line.split(':', 1)
                    rows.append([parts[0].strip(), parts[1].strip()])
            
            if rows:
                table = Table(rows, colWidths=[2.5*inch, 3*inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ecf0f1')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.HexColor('#2c3e50')),
                    ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 8),  # 更小的字体
                    ('FONTSIZE', (0, 1), (-1, -1), 7),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 5),
                    ('TOPPADDING', (0, 0), (-1, -1), 5),
                    ('LEFTPADDING', (0, 0), (-1, -1), 5),
                    ('RIGHTPADDING', (0, 0), (-1, -1), 5),
                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                    ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
                ]))
                return table
        except Exception as e:
            print(f"      警告: 表格解析失败 - {e}")
        
        return None
    
    def _parse_markdown_table_improved(self, lines: List[str]) -> Table:
        """解析Markdown表格（改进版 - 更好的自适应 + 文本清理）"""
        try:
            rows = []
            
            for line in lines:
                # 跳过分隔行（如 |---|---|）
                if '---' in line or line.strip() == '':
                    continue
                
                # 处理不同类型的分隔符
                if '||' in line:
                    # 双管道符分隔
                    cells = [cell.strip() for cell in line.split('||')]
                elif '|' in line:
                    # 单管道符分隔
                    cells = [cell.strip() for cell in line.split('|')]
                else:
                    # 可能是没有管道符的表格数据，尝试按空格分割
                    continue
                
                # 移除空的首尾元素
                cells = [cell for cell in cells if cell]
                
                # 清理单元格内容（应用文本清理）
                cleaned_cells = []
                for cell in cells:
                    # 先清理文本格式
                    cell = self._clean_text(cell)
                    # 移除多余的标记
                    cell = cell.replace('I ', '').replace(' I', '').strip()
                    # 截断过长的内容（更激进的截断）
                    if len(cell) > 50:
                        cell = cell[:47] + '...'
                    cleaned_cells.append(cell)
                
                if cleaned_cells and len(cleaned_cells) > 1:
                    rows.append(cleaned_cells)
            
            if not rows or len(rows) < 1:
                return None
            
            # 计算列宽（更智能的分配 - 改进版）
            num_cols = max(len(row) for row in rows)  # 使用最多列数
            
            # 确保所有行都有相同列数
            for i, row in enumerate(rows):
                while len(row) < num_cols:
                    row.append('')  # 补充空单元格
            
            # A4页面可用宽度约为 18cm（595pt - 2*1.5cm边距）
            available_width = 18 * cm
            
            # 根据列数智能分配（更激进的压缩）
            if num_cols <= 2:
                col_widths = [available_width / num_cols] * num_cols
            elif num_cols <= 4:
                col_widths = [available_width / num_cols * 0.92] * num_cols
            elif num_cols <= 6:
                # 4-6列使用更小的宽度
                col_widths = [available_width / num_cols * 0.88] * num_cols
            else:
                # 超过6列时使用最小宽度
                col_widths = [available_width / num_cols * 0.82] * num_cols
            
            # 创建表格
            table = Table(rows, colWidths=col_widths, repeatRows=1)
            
            # 应用优化的样式（改进版 - 更好的文字适配 + 防止溢出）
            table.setStyle(TableStyle([
                # 表头样式
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495e')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),  # 改为左对齐，更好的可读性
                ('FONTNAME', (0, 0), (-1, 0), self.chinese_font if self.has_chinese_support else 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 6 if num_cols > 5 else 7),  # 更小字体
                ('BOTTOMPADDING', (0, 0), (-1, 0), 4),
                ('TOPPADDING', (0, 0), (-1, 0), 4),
                
                # 数据行样式
                ('FONTSIZE', (0, 1), (-1, -1), 5 if num_cols > 5 else 6),  # 更小字体避免超出
                ('FONTNAME', (0, 1), (-1, -1), self.chinese_font if self.has_chinese_support else 'Helvetica'),
                ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                ('TOPPADDING', (0, 1), (-1, -1), 2),
                ('BOTTOMPADDING', (0, 1), (-1, -1), 2),
                ('LEFTPADDING', (0, 0), (-1, -1), 2),  # 更小的内边距
                ('RIGHTPADDING', (0, 0), (-1, -1), 2),
                
                # 边框和网格
                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#bdc3c7')),
                ('VALIGN', (0, 0), (-1, -1), 'TOP'),  # 顶部对齐，避免溢出
                
                # 交替行颜色
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8f9fa')]),
                
                # 文字自动换行和适配（关键：防止溢出）
                ('WORDWRAP', (0, 0), (-1, -1), 'CJK' if self.has_chinese_support else 'LTR'),
                ('SPLITLONGWORDS', (0, 0), (-1, -1), 1),  # 允许拆分长单词
                ('LEADING', (0, 0), (-1, -1), 8),  # 更小的行高
            ]))
            
            return table
            
        except Exception as e:
            print(f"      警告: Markdown表格解析失败 - {e}")
            return None
    
    def _split_long_text(self, text: str, max_length: int = 2000) -> List[str]:
        """分割过长的文本（在句子边界）"""
        if len(text) <= max_length:
            return [text]
        
        chunks = []
        current_chunk = ""
        
        # 按句子分割（简单处理）
        sentences = re.split(r'([.!?]\s+)', text)
        
        for i in range(0, len(sentences), 2):
            sentence = sentences[i]
            delimiter = sentences[i+1] if i+1 < len(sentences) else ""
            
            if len(current_chunk) + len(sentence) + len(delimiter) > max_length:
                if current_chunk:
                    chunks.append(current_chunk)
                current_chunk = sentence + delimiter
            else:
                current_chunk += sentence + delimiter
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks if chunks else [text]
    
    def _format_company_name(self, company: str) -> str:
        """
        格式化公司名称为：公司全称 (TICKER)
        
        输入示例:
        - "Apple Inc" → "Apple Inc (AAPL)"
        - "nvda" → "NVIDIA Corporation (NVDA)"
        - "9880.hk" → "9880.HK"（港股保持原样）
        - "贵州茅台" → "贵州茅台"（中文保持原样）
        """
        # 检测港股代码（如 9880.hk, 0700.hk）
        if re.match(r'^\d{4,5}\.(hk|HK)$', company, re.IGNORECASE):
            return company.upper()  # 港股代码直接大写返回
        
        # 检测A股代码（如 600519.sh, 000001.sz）
        if re.match(r'^\d{6}\.(sh|sz|SH|SZ)$', company, re.IGNORECASE):
            return company.upper()  # A股代码直接大写返回
        
        # 检测是否包含中文
        if re.search(r'[\u4e00-\u9fff]', company):
            # 包含中文，直接返回（可能是中文公司名）
            return company
        
        # 常见公司名称映射（可以扩展）
        company_mappings = {
            'apple': 'Apple Inc',
            'aapl': 'Apple Inc',
            'microsoft': 'Microsoft Corporation',
            'msft': 'Microsoft Corporation',
            'nvda': 'NVIDIA Corporation',
            'nvidia': 'NVIDIA Corporation',
            'tesla': 'Tesla Inc',
            'tsla': 'Tesla Inc',
            'meta': 'Meta Platforms Inc',
            'amazon': 'Amazon.com Inc',
            'amzn': 'Amazon.com Inc',
            'google': 'Alphabet Inc',
            'googl': 'Alphabet Inc',
            'goog': 'Alphabet Inc',
            'alphabet': 'Alphabet Inc',
        }
        
        # Ticker映射
        ticker_mappings = {
            'apple inc': 'AAPL',
            'apple': 'AAPL',
            'microsoft corporation': 'MSFT',
            'microsoft': 'MSFT',
            'nvidia corporation': 'NVDA',
            'nvidia': 'NVDA',
            'tesla inc': 'TSLA',
            'tesla': 'TSLA',
            'meta platforms inc': 'META',
            'meta': 'META',
            'amazon.com inc': 'AMZN',
            'amazon': 'AMZN',
            'alphabet inc': 'GOOGL',
            'google': 'GOOGL',
        }
        
        company_lower = company.lower().strip()
        
        # 如果已经包含括号格式，直接返回
        if '(' in company and ')' in company:
            # 确保ticker是大写
            match = re.match(r'(.+?)\s*\(([^)]+)\)', company)
            if match:
                name, ticker = match.groups()
                return f"{name.strip()} ({ticker.strip().upper()})"
            return company
        
        # 查找公司全称
        full_name = company_mappings.get(company_lower, company)
        
        # 查找或推断ticker
        ticker = None
        
        # 1. 从映射中查找
        ticker = ticker_mappings.get(full_name.lower())
        if not ticker:
            ticker = ticker_mappings.get(company_lower)
        
        # 2. 如果输入本身看起来像ticker（短且全大写）
        if not ticker and len(company) <= 5 and company.isupper():
            ticker = company
        
        # 3. 如果输入是短代码，转为大写作为ticker
        if not ticker and len(company_lower) <= 5:
            ticker = company.upper()
            # 同时尝试获取全称
            if company_lower in company_mappings:
                full_name = company_mappings[company_lower]
        
        # 4. 如果还是没有ticker，从公司名称提取首字母
        if not ticker:
            # 提取大写字母或单词首字母
            words = re.findall(r'\b[A-Z][a-z]*', full_name)
            if words:
                ticker = ''.join(word[0] for word in words[:4]).upper()
            else:
                ticker = full_name[:4].upper()
        
        # 格式化输出
        return f"{full_name} ({ticker})"
    
    def _clean_text(self, text: str) -> str:
        """清理文本（移除markdown格式和HTML，修复空格问题）"""
        # 先移除markdown粗体（转换为HTML粗体）
        text = re.sub(r'\*\*([^*]+)\*\*', r'<b>\1</b>', text)
        text = re.sub(r'__([^_]+)__', r'<b>\1</b>', text)
        
        # 移除所有单独的 * 和 _（防止字体不一致）
        text = re.sub(r'(?<!\*)\*(?!\*)', '', text)  # 移除单独的 *
        text = re.sub(r'(?<!_)_(?!_)', '', text)      # 移除单独的 _
        
        # 移除所有剩余的 * 和 _
        text = text.replace('*', '')
        text = text.replace('_', '')
        
        # 修复缺少空格的问题
        # 数字+单位+单词: "53.6millioninrevenue" → "53.6 million in revenue"
        text = re.sub(r'([0-9.]+)(million|billion|thousand|M|B|K)([a-z])', r'\1 \2 \3', text, flags=re.IGNORECASE)
        # 数字+单位: "53.6million" → "53.6 million"
        text = re.sub(r'([0-9.]+)(million|billion|thousand)\b', r'\1 \2', text, flags=re.IGNORECASE)
        # 数字+单位缩写+单词: "53.6Mof" → "53.6M of"
        text = re.sub(r'([0-9.]+)([MBK])([a-z])', r'\1 \2 \3', text, flags=re.IGNORECASE)
        # 单词+数字: "revenue53.6" → "revenue 53.6"（至少3个字母，避免拆分"AI"）
        text = re.sub(r'([a-z]{3,})([0-9.]+)', r'\1 \2', text, flags=re.IGNORECASE)
        
        # Q3/Q4等季度标识: "Q32025" → "Q3 2025"
        text = re.sub(r'(Q[1-4])([0-9]{4})', r'\1 \2', text)
        text = re.sub(r'(Q[1-4])([a-z])', r'\1 \2', text, flags=re.IGNORECASE)
        
        # 常见单词粘连修复（先处理长单词）
        long_words = ['incurred', 'substantial', 'valuation', 'quarterly', 'revenue', 'million', 'billion', 'company', 'posting', 'losses', 'scales', 'scenario', 'sideways']
        for word in long_words:
            text = re.sub(rf'\b{word}([A-Z0-9])', rf'{word} \1', text, flags=re.IGNORECASE)
            text = re.sub(rf'([A-Z0-9]){word}\b', rf'\1 {word}', text, flags=re.IGNORECASE)
        
        # 再处理短单词
        common_words = ['for', 'but', 'and', 'the', 'in', 'on', 'at', 'to', 'of', 'a', 'an', 'is', 'are', 'was', 'were', 'has', 'have', 'had', 'with', 'from', 'by', 'as', 'if', 'or', 'not', 'this', 'that', 'these', 'those', 'net', 'loss', 'amid']
        for word in common_words:
            text = re.sub(rf'\b{word}([A-Z0-9])', rf'{word} \1', text, flags=re.IGNORECASE)
            text = re.sub(rf'([A-Z0-9]){word}\b', rf'\1 {word}', text, flags=re.IGNORECASE)
        
        # 移除markdown删除线
        text = re.sub(r'~~([^~]+)~~', r'\1', text)
        
        # 移除markdown标题
        text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
        
        # 清理HTML实体
        text = text.replace('&lt;', '<').replace('&gt;', '>').replace('&amp;', '&')
        
        # 规范化空格
        text = re.sub(r'\s+', ' ', text)
        
        # 限制最大长度以避免PDF渲染问题
        if len(text) > 5000:
            text = text[:5000] + "... (truncated)"
        
        return text
    
    def _remove_chinese_from_title(self, title: str) -> str:
        """从标题中移除中文（如果报告是英文的）"""
        # 检测是否包含中文
        if re.search(r'[\u4e00-\u9fff]', title):
            # 移除中文部分（包括括号）
            # 例如: "5. AI-Powered Deep Insights & Predictions (AI深度洞察与预测)"
            #      → "5. AI-Powered Deep Insights & Predictions"
            # 匹配括号中的中文
            title = re.sub(r'\s*\([^)]*[\u4e00-\u9fff][^)]*\)', '', title)
            # 匹配其他形式的中文（如 "AI深度洞察与预测"）
            title = re.sub(r'[\u4e00-\u9fff]+', '', title)
            # 清理多余空格
            title = re.sub(r'\s+', ' ', title).strip()
        return title
    
    def _add_page_number(self, canvas, doc):
        """添加页码"""
        page_num = canvas.getPageNumber()
        text = f"Page {page_num}"
        
        # 在页面底部居中显示页码
        canvas.saveState()
        canvas.setFont('Helvetica', 9)
        canvas.setFillColor(colors.HexColor('#7f8c8d'))
        
        # 计算文本宽度以居中
        text_width = canvas.stringWidth(text, 'Helvetica', 9)
        page_width = doc.pagesize[0]
        x = (page_width - text_width) / 2
        y = 0.75*cm  # 距离底部0.75cm
        
        canvas.drawString(x, y, text)
        canvas.restoreState()
    
    def _create_references_section(self, references_text: str) -> List:
        """创建References和Citations章节"""
        story = []
        
        # 章节标题
        story.append(Paragraph("<b>📚 References and Citations</b>", self.styles['CustomHeading1']))
        story.append(Spacer(1, 0.12*inch))
        
        # 解析references文本
        lines = references_text.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # 处理引用编号和内容（如 **[1]** Source）
            if line.startswith('**[') and ']**' in line:
                match = re.match(r'\*\*\[(\d+)\]\*\*\s+(.+)', line)
                if match:
                    num, source = match.groups()
                    story.append(Paragraph(
                        f"<b>[{num}]</b> {source}",
                        ParagraphStyle(
                            name=f'Ref{num}',
                            fontSize=9,
                            textColor=colors.HexColor('#2c3e50'),
                            spaceAfter=3
                        )
                    ))
            # 处理URL行（如 🔗 https://...）
            elif line.startswith('🔗') or line.startswith('http'):
                url = line.replace('🔗', '').strip()
                # 截断过长的URL
                if len(url) > 80:
                    display_url = url[:75] + "..."
                else:
                    display_url = url
                story.append(Paragraph(
                    f'<font color="#3498db" size=8><u>{display_url}</u></font>',
                    ParagraphStyle(
                        name='RefURL',
                        fontSize=8,
                        textColor=colors.HexColor('#3498db'),
                        leftIndent=15,
                        spaceAfter=8
                    )
                ))
            # 其他说明性文本
            elif line.startswith('**') or line.startswith('This report'):
                clean_line = self._clean_text(line)
                story.append(Paragraph(clean_line, self.styles['CustomBody']))
                story.append(Spacer(1, 0.06*inch))
            # 列表项
            elif line.startswith('-'):
                clean_line = self._clean_text(line[1:].strip())
                story.append(Paragraph(
                    f"• {clean_line}",
                    ParagraphStyle(
                        name='RefList',
                        fontSize=9,
                        leftIndent=15,
                        spaceAfter=4
                    )
                ))
        
        return story


def convert_markdown_to_pdf(markdown_path: str):
    """将markdown报告转换为PDF（使用优化版生成器）"""
    print(f"\n📄 正在转换报告为优化PDF格式...")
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
    output_path = markdown_path.replace('.md', '_improved.pdf')
    generator = ProfessionalPDFGenerator()
    generator.generate_report_pdf(company, report_data, output_path)
    
    return output_path


def main():
    """主函数"""
    import sys
    
    if len(sys.argv) < 2:
        print("使用方法: python pdf_generator_improved.py <markdown_report_path>")
        print("示例: python pdf_generator_improved.py reports/nvda_20251108_124315.md")
        sys.exit(1)
    
    markdown_path = sys.argv[1]
    
    if not os.path.exists(markdown_path):
        print(f"❌ 文件不存在: {markdown_path}")
        sys.exit(1)
    
    pdf_path = convert_markdown_to_pdf(markdown_path)
    print(f"\n✨ 优化版PDF生成完成!")
    print(f"   输出: {pdf_path}")
    print(f"\n💡 现在可以查看专业格式的PDF报告了！")


if __name__ == "__main__":
    main()

