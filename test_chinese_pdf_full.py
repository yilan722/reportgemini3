#!/usr/bin/env python3
"""
测试完整中文PDF生成
"""
from pdf_generator_improved import ProfessionalPDFGenerator
from datetime import datetime

# 测试数据
test_company = "9880.HK"
test_report_data = {
    'metadata': {
        'report_id': 'TEST-' + datetime.now().strftime('%Y%m%d-%H%M%S'),
        'timestamp': datetime.now().isoformat()
    },
    'executiveSummary': '''
    港股9880.HK公司是一家在香港上市的领先企业。
    
    核心业务包括：
    1. 科技创新与研发
    2. 市场拓展与销售
    3. 战略投资与并购
    
    主要亮点：
    - 营收增长：同比增长25%
    - 利润率：毛利率达到40%
    - 市场份额：行业领先地位
    ''',
    'fundamentalAnalysis': '''
    ## 1. 财务表现
    
    公司2023年实现营收100亿港元，同比增长25%。
    
    关键指标：
    - 毛利率：40%
    - 净利率：15%
    - ROE：18%
    
    ## 2. 竞争优势
    
    公司在以下领域具有明显优势：
    1. 技术研发实力强
    2. 品牌知名度高
    3. 渠道覆盖广
    ''',
    'businessSegments': '''
    ## 业务板块分析
    
    ### 核心业务A
    贡献营收60亿港元，占比60%
    
    ### 新兴业务B
    贡献营收30亿港元，占比30%
    
    ### 其他业务
    贡献营收10亿港元，占比10%
    ''',
    'growthCatalysts': '''
    ## 增长驱动力
    
    1. 市场需求持续增长
    2. 技术创新带来新机遇
    3. 国际化战略推进
    ''',
    'valuationAnalysis': '''
    ## 估值分析
    
    当前PE：15倍
    合理PE区间：12-18倍
    目标价：150港元
    投资评级：买入
    '''
}

print("=" * 80)
print("🧪 测试中文PDF生成")
print("=" * 80)
print(f"\n公司: {test_company}")
print(f"测试内容: 包含中文、英文、数字、港股代码")
print("\n生成PDF中...")

# 生成PDF
generator = ProfessionalPDFGenerator()
output_path = "reports/test_chinese_full.pdf"
generator.generate_report_pdf(test_company, test_report_data, output_path)

print(f"\n✅ 测试完成！")
print(f"📄 PDF文件: {output_path}")
print(f"\n请打开PDF检查：")
print(f"  1. 首页标题是否显示为：9880.HK")
print(f"  2. 中文是否正常显示")
print(f"  3. 排版是否正常")



