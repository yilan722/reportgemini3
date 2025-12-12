"""
文本清理器 - 修复格式混乱问题
处理 AI 生成内容中的格式标记和空格问题
"""
import re


class TextCleaner:
    """清理和修复文本格式问题"""
    
    @staticmethod
    def clean_markdown_content(content: str) -> str:
        """
        清理 Markdown 内容中的格式问题
        
        主要修复：
        1. 移除不当的 * 和 _ 标记（防止意外的斜体/粗体）
        2. 修复词语粘连问题
        3. 修复空格缺失
        4. 保持正常的表格和标题格式
        
        Args:
            content: 原始内容
            
        Returns:
            清理后的内容
        """
        if not content:
            return content
        
        lines = content.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # 如果是表格行，特殊处理
            if line.strip().startswith('|') and line.strip().endswith('|'):
                line = TextCleaner._clean_table_row(line)
            # 如果是标题行，保留
            elif line.strip().startswith('#'):
                pass
            # 如果是分隔符行，保留
            elif '---' in line and '|' in line:
                pass
            # 如果是普通文本，清理格式标记
            else:
                line = TextCleaner._clean_paragraph_text(line)
            
            cleaned_lines.append(line)
        
        return '\n'.join(cleaned_lines)
    
    @staticmethod
    def _clean_table_row(line: str) -> str:
        """
        清理表格行中的格式问题
        
        修复：
        - 移除单元格内的 **, *, _, ~~ 标记
        - 保持表格结构 | 符号
        """
        if not '|' in line:
            return line
        
        parts = line.split('|')
        cleaned_parts = []
        
        for part in parts:
            # 移除格式标记
            part = re.sub(r'\*\*([^*]+)\*\*', r'\1', part)  # **bold** → text
            part = re.sub(r'__([^_]+)__', r'\1', part)      # __bold__ → text
            part = re.sub(r'\*([^*]+)\*', r'\1', part)      # *italic* → text
            part = re.sub(r'_([^_]+)_', r'\1', part)        # _italic_ → text
            part = re.sub(r'~~([^~]+)~~', r'\1', part)      # ~~strike~~ → text
            
            # 修复粘连问题：如果看到大写字母紧挨着小写字母，可能缺少空格
            # 例如: "AIrevenue" → "AI revenue"
            part = re.sub(r'([A-Z]{2,})([a-z]+)', r'\1 \2', part)
            
            # 修复数字和单位粘连
            # 例如: "$200Mof" → "$200M of"
            part = re.sub(r'([0-9.]+[BMK])([a-z])', r'\1 \2', part)
            
            cleaned_parts.append(part)
        
        return '|'.join(cleaned_parts)
    
    @staticmethod
    def _clean_paragraph_text(line: str) -> str:
        """
        清理段落文本中的格式问题
        
        修复：
        1. 移除单个 * 和 _ （它们会被解析为斜体）
        2. 保留成对的 ** 和 __ （正常的粗体）
        3. 修复词语粘连
        4. 修复空格问题
        """
        if not line.strip():
            return line
        
        # 修复问题1：移除单独的 * 和 _ （不在成对使用时）
        # 策略：如果 * 或 _ 出现在单词中间，很可能是错误
        
        # 先保护正常的粗体标记 **text**
        protected_bold = []
        def protect_bold(match):
            idx = len(protected_bold)
            protected_bold.append(match.group(0))
            return f'<<<BOLD{idx}>>>'
        
        line = re.sub(r'\*\*([^*]+)\*\*', protect_bold, line)
        line = re.sub(r'__([^_]+)__', protect_bold, line)
        
        # 现在移除所有剩余的 * 和 _ （更彻底）
        # 例如: "200M*i*n" → "200M in", "10.4*Bvaluationamid*40M" → "10.4 B valuation amid 40M"
        # 先移除所有单独的 * 和 _（不在成对标记中的）
        line = re.sub(r'(?<!\*)\*(?!\*)', '', line)  # 移除单独的 *
        line = re.sub(r'(?<!_)_(?!_)', '', line)      # 移除单独的 _
        
        # 移除所有剩余的 * 和 _（包括成对的，因为PDF不需要Markdown格式）
        line = line.replace('*', '')
        line = line.replace('_', '')
        
        # 恢复被保护的粗体
        for idx, bold_text in enumerate(protected_bold):
            line = line.replace(f'<<<BOLD{idx}>>>', bold_text)
        
        # 修复问题2：词语粘连
        # 例如: "revenuebyDecember" → "revenue by December"
        # 策略：小写字母后紧跟大写字母，插入空格
        line = re.sub(r'([a-z])([A-Z])', r'\1 \2', line)
        
        # 修复问题3：数字和单位与后续词语粘连
        # 例如: "$200Mof" → "$200M of", "240.3Mtotal" → "240.3M total"
        line = re.sub(r'([0-9.]+[BMK万亿])([a-z])', r'\1 \2', line, flags=re.IGNORECASE)
        
        # 修复问题4：Q3/Q4等季度标识后的空格（优先级最高）
        line = re.sub(r'(Q[1-4])([0-9]{4})', r'\1 \2', line)  # Q32025 → Q3 2025
        line = re.sub(r'(Q[1-4])([a-z])', r'\1 \2', line, flags=re.IGNORECASE)  # Q3but → Q3 but
        
        # 修复问题4.1：数字和单词粘连（更彻底）
        # 例如: "53.6millioninrevenue" → "53.6 million in revenue"
        # 先处理数字+单位+单词的情况（优先级最高）
        line = re.sub(r'([0-9.]+)(million|billion|thousand|M|B|K)([a-z])', r'\1 \2 \3', line, flags=re.IGNORECASE)
        # 处理数字+单位（如 "53.6million" → "53.6 million"）
        line = re.sub(r'([0-9.]+)(million|billion|thousand)\b', r'\1 \2', line, flags=re.IGNORECASE)
        # 处理数字+单位缩写+单词（如 "53.6Mof" → "53.6M of"）
        line = re.sub(r'([0-9.]+)([MBK])([a-z])', r'\1 \2 \3', line, flags=re.IGNORECASE)
        # 处理单词+数字（如 "revenue53.6" → "revenue 53.6"）
        line = re.sub(r'([a-z]{3,})([0-9.]+)', r'\1 \2', line, flags=re.IGNORECASE)  # 至少3个字母，避免拆分"AI"
        
        # 修复问题4.2：常见单词粘连（更全面）
        # 例如: "forQ32025butincurred" → "for Q3 2025 but incurred"
        # 先处理长单词（避免误拆分）
        long_words = ['incurred', 'substantial', 'valuation', 'quarterly', 'revenue', 'million', 'billion', 'company', 'posting', 'losses', 'scales', 'scenario', 'sideways']
        for word in long_words:
            # 单词前缺少空格（如 "forincurred" → "for incurred"）
            line = re.sub(rf'\b{word}([A-Z0-9])', rf'{word} \1', line, flags=re.IGNORECASE)
            # 单词后缺少空格（如 "incurredasubstantial" → "incurred a substantial"）
            line = re.sub(rf'([A-Z0-9]){word}\b', rf'\1 {word}', line, flags=re.IGNORECASE)
        
        # 再处理短单词（但排除 "are"，因为它可能被拆分，需要特殊处理）
        common_words = ['for', 'but', 'and', 'the', 'in', 'on', 'at', 'to', 'of', 'a', 'an', 'is', 'was', 'were', 'has', 'have', 'had', 'with', 'from', 'by', 'as', 'if', 'or', 'not', 'this', 'that', 'these', 'those', 'net', 'loss', 'amid']
        for word in common_words:
            # 单词前缺少空格（如 "forQ3" → "for Q3"）
            line = re.sub(rf'\b{word}([A-Z0-9])', rf'{word} \1', line, flags=re.IGNORECASE)
            # 单词后缺少空格（如 "Q3but" → "Q3 but"）
            line = re.sub(rf'([A-Z0-9]){word}\b', rf'\1 {word}', line, flags=re.IGNORECASE)
        
        # 修复问题4.3：缺少的空格（大写字母后跟小写字母）
        # 例如: "AIrevenue" → "AI revenue"
        line = re.sub(r'([A-Z]{2,})([a-z]+)', r'\1 \2', line)
        
        # 修复问题5：修复部分拆分的单词（用户报告的问题）
        # 这些必须在完全拆分的单词修复之前执行，避免被其他规则干扰
        # 按长度排序，长单词优先
        partial_split_fixes = [
            # 用户报告的问题单词（优先级最高）
            # 注意：R 是单个字母，\b 可能不匹配，使用 (?<![a-zA-Z]) 来确保前面不是字母
            # 先处理后面跟其他字符的情况（如 "R are earth" → "Rare earth"）
            (r'(?<![a-zA-Z])R\s+are(?=\s|$)', 'Rare'),  # 修复 "R are " → "Rare "
            (r'(?<![a-zA-Z])r\s+are(?=\s|$)', 'rare'),
            # 再处理单词边界的情况
            (r'(?<![a-zA-Z])R\s+are\b', 'Rare'),  # 修复 "R are" → "Rare"（单词边界）
            (r'(?<![a-zA-Z])r\s+are\b', 'rare'),
            (r'\bMag\s+net\b', 'Magnet'),
            (r'\bmag\s+net\b', 'magnet'),
            # 修复 "a dditional" → "additional"（需要特殊处理，因为可能后面跟其他字符）
            # 先处理后面跟其他字符的情况（如 "a dditionally" → "additionally"）
            (r'\ba\s+dditional([a-z])', r'additional\1'),  # 修复 "a dditionally" → "additionally"
            (r'\bA\s+dditional([a-z])', r'Additional\1'),
            # 再处理单词边界的情况
            (r'\ba\s+dditional\b', 'additional'),  # 修复 "a dditional" → "additional"（单词边界）
            (r'\bA\s+dditional\b', 'Additional'),
            # 最后处理后面跟空格的情况
            (r'\ba\s+dditional\s+', 'additional '),  # 修复 "a dditional " → "additional "
            (r'\bA\s+dditional\s+', 'Additional '),
            (r'\bCh\s+in\s+a\s+', 'China '),  # 修复 "Ch in a " → "China "
            (r'\bch\s+in\s+a\s+', 'china '),
            (r'\bCh\s+in\s+a\b', 'China'),  # 修复 "Ch in a" → "China"（单词边界）
            (r'\bch\s+in\s+a\b', 'china'),
            (r'\bCh\s+ina\b', 'China'),  # 修复 "Ch ina" → "China"
            (r'\bch\s+ina\b', 'china'),
            (r'\ba\s+nd\b', 'and'),
            (r'\bA\s+nd\b', 'And'),
            # 其他常见拆分
            (r'\ba\s+djusted\b', 'adjusted'),
            (r'\bA\s+djusted\b', 'Adjusted'),
            (r'\ba\s+nalyst\b', 'analyst'),
            (r'\bA\s+nalyst\b', 'Analyst'),
            (r'\ba\s+nticipated\b', 'anticipated'),
            (r'\bA\s+nticipated\b', 'Anticipated'),
            (r'\bo\s+perational\b', 'operational'),
            (r'\bO\s+perational\b', 'Operational'),
            (r'\bp\s+rior\b', 'prior'),
            (r'\bP\s+rior\b', 'Prior'),
            (r'\bv\s+alidates\b', 'validates'),
            (r'\bV\s+alidates\b', 'Validates'),
            (r'\be\s+bitda\b', 'ebitda'),
            (r'\bE\s+bitda\b', 'EBITDA'),
            (r'\be\s+ps\b', 'eps'),
            (r'\bE\s+ps\b', 'EPS'),
            (r'\bE\s+B\s+I\s+T\s+D\s+A\b', 'EBITDA'),
            (r'\bE\s+P\s+S\b', 'EPS'),
            (r'\bbe\s+at\b', 'beat'),
            (r'\bBe\s+at\b', 'Beat'),
            # 更多常见拆分模式
            (r'\bTh\s+e\b', 'The'),
            (r'\bth\s+e\b', 'the'),
            (r'\bTh\s+is\b', 'This'),
            (r'\bth\s+is\b', 'this'),
            (r'\bTh\s+at\b', 'That'),
            (r'\bth\s+at\b', 'that'),
            (r'\bCo\s+mpany\b', 'Company'),
            (r'\bco\s+mpany\b', 'company'),
            (r'\bRe\s+venue\b', 'Revenue'),
            (r'\bre\s+venue\b', 'revenue'),
            (r'\bMa\s+terial\b', 'Material'),
            (r'\bma\s+terial\b', 'material'),
            (r'\bMa\s+terials\b', 'Materials'),
            (r'\bma\s+terials\b', 'materials'),
        ]
        
        for pattern, replacement in partial_split_fixes:
            line = re.sub(pattern, replacement, line, flags=re.IGNORECASE)
        
        # 修复问题5.1：处理被完全拆分的单词（优先级从长到短）
        # 例如: "o f t h e" → "of the", "i n" → "in"
        word_fixes = [
            (r'\bo\s+f\s+t\s+h\s+e\b', 'of the'),
            (r'\bo\s+f\b', 'of'),
            (r'\bt\s+h\s+e\b', 'the'),
            (r'\bi\s+n\b', 'in'),
            (r'\ba\s+t\b', 'at'),
            (r'\bi\s+s\b', 'is'),
            (r'\bo\s+n\b', 'on'),
            (r'\bb\s+y\b', 'by'),
            (r'\bt\s+o\b', 'to'),
            (r'\ba\s+n\s+d\b', 'and'),
            (r'\bf\s+o\s+r\b', 'for'),
        ]
        
        for pattern, replacement in word_fixes:
            line = re.sub(pattern, replacement, line, flags=re.IGNORECASE)
        
        # 修复问题6：单位和数字之间的不当空格
        # 修复: "$ 200" → "$200", "200 %" → "200%"
        line = re.sub(r'\$\s+([0-9])', r'$\1', line)
        line = re.sub(r'¥\s+([0-9])', r'¥\1', line)
        line = re.sub(r'([0-9])\s+%', r'\1%', line)
        line = re.sub(r'([0-9])\s+([BMK万亿])\b', r'\1\2', line)
        
        # 修复问题7：删除线标记
        line = re.sub(r'~~([^~]+)~~', r'\1', line)
        
        # 修复问题6：多余的空格（但保留必要的空格）
        # 注意：不要过度压缩空格，因为可能影响被拆分的单词修复
        # 只压缩连续的空格（2个或更多）
        line = re.sub(r' {2,}', ' ', line)
        
        return line
    
    @staticmethod
    def clean_report_json(report_json: dict) -> dict:
        """
        清理整个报告 JSON 中的所有章节
        
        Args:
            report_json: 原始报告 JSON
            
        Returns:
            清理后的报告 JSON
        """
        cleaned = {}
        
        for key, value in report_json.items():
            if isinstance(value, str):
                cleaned[key] = TextCleaner.clean_markdown_content(value)
            else:
                cleaned[key] = value
        
        return cleaned
    
    @staticmethod
    def validate_text_quality(content: str) -> dict:
        """
        验证文本质量，检测潜在的格式问题
        
        Returns:
            包含检测结果的字典
        """
        issues = []
        
        # 检测1：单独的 * 或 _
        single_asterisks = len(re.findall(r'(?<!\*)\*(?!\*)', content))
        single_underscores = len(re.findall(r'(?<!_)_(?!_)', content))
        
        if single_asterisks > 10:
            issues.append(f"Found {single_asterisks} single asterisks (*) - may cause italic formatting issues")
        
        if single_underscores > 10:
            issues.append(f"Found {single_underscores} single underscores (_) - may cause italic formatting issues")
        
        # 检测2：词语粘连（小写字母后紧跟大写字母，且不是首字母缩写）
        word_merges = re.findall(r'[a-z][A-Z][a-z]', content)
        if len(word_merges) > 5:
            issues.append(f"Found {len(word_merges)} potential word merges (e.g., 'revenueBy')")
            issues.append(f"Examples: {', '.join(set(word_merges[:5]))}")
        
        # 检测3：数字单位粘连
        unit_merges = re.findall(r'[0-9.]+[BMK][a-z]', content)
        if len(unit_merges) > 3:
            issues.append(f"Found {len(unit_merges)} number-unit merges (e.g., '200Mof')")
            issues.append(f"Examples: {', '.join(set(unit_merges[:3]))}")
        
        return {
            "has_issues": len(issues) > 0,
            "issue_count": len(issues),
            "issues": issues,
            "single_asterisks": single_asterisks,
            "single_underscores": single_underscores
        }


# 便捷函数
def clean_text(text: str) -> str:
    """便捷函数：清理文本"""
    return TextCleaner.clean_markdown_content(text)


def clean_report(report_json: dict) -> dict:
    """便捷函数：清理报告"""
    return TextCleaner.clean_report_json(report_json)


def validate_text(text: str) -> dict:
    """便捷函数：验证文本"""
    return TextCleaner.validate_text_quality(text)

