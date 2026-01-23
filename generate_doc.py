"""
生成项目技术文档 Word 报告
"""

from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn

doc = Document()

# 设置标题
title = doc.add_heading('AI 作文评分系统技术文档', 0)
title.alignment = WD_ALIGN_PARAGRAPH.CENTER

doc.add_paragraph('版本: v1.6 | 更新日期: 2026年1月24日')
doc.add_paragraph('—' * 50)

# 目录
doc.add_heading('目录', level=1)
toc_items = [
    '1. 项目概述',
    '2. 系统架构设计',
    '3. 技术栈选型',
    '4. 项目文件结构',
    '5. 核心模块详解',
    '6. 关键代码实现',
    '7. 部署指南',
    '8. 常见问题与解决方案',
    '9. 未来迭代方向'
]
for item in toc_items:
    doc.add_paragraph(item)

doc.add_page_break()

# 1. 项目概述
doc.add_heading('1. 项目概述', level=1)
doc.add_heading('1.1 项目背景', level=2)
doc.add_paragraph('''
本项目旨在构建一个基于大语言模型（LLM）的智能作文评分系统。系统能够：
• 对学生作文进行多维度评分（遣词造句、逻辑结构、内容论证、风格语气）
• 自动检测并纠正文中的错别字、病句
• 根据作文材料/题目要求判断是否跑题
• 提供针对性的修改建议
• 对薄弱段落进行范文重写示范
• 支持导出 Word/PDF/JSON 格式的评分报告
''')

doc.add_heading('1.2 核心功能', level=2)
features = [
    ('智能评分', '基于 DeepSeek API，采用 60 分制多维度评分体系'),
    ('审题分析', '对照材料要求检查立意是否准确、是否跑题'),
    ('纠错功能', '自动识别错别字、病句，并给出修改建议'),
    ('范文重写', '选取最薄弱段落进行升格重写'),
    ('报告导出', '支持 Word、PDF、JSON 三种格式'),
    ('历史记录', '保存评分历史，支持快速切换查看'),
]
table = doc.add_table(rows=1, cols=2)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = '功能'
hdr_cells[1].text = '说明'
for name, desc in features:
    row = table.add_row().cells
    row[0].text = name
    row[1].text = desc

doc.add_page_break()

# 2. 系统架构设计
doc.add_heading('2. 系统架构设计', level=1)
doc.add_heading('2.1 整体架构', level=2)
doc.add_paragraph('''
系统采用经典的三层架构：

┌─────────────────────────────────────────────────────┐
│                    前端展示层                         │
│              (Streamlit Web UI)                      │
├─────────────────────────────────────────────────────┤
│                    业务逻辑层                         │
│   (Prompt 模板 | API 调用 | 数据处理 | 报告生成)       │
├─────────────────────────────────────────────────────┤
│                    外部服务层                         │
│              (DeepSeek LLM API)                      │
└─────────────────────────────────────────────────────┘
''')

doc.add_heading('2.2 数据流', level=2)
doc.add_paragraph('''
1. 用户在 Streamlit 界面输入作文材料、标题和正文
2. 系统构建 Prompt（系统提示词 + 用户提示词）
3. 调用 DeepSeek API，指定 response_format 为 JSON
4. 解析 API 返回的 JSON 数据
5. 在界面展示评分雷达图、纠错建议、提升锦囊等
6. 用户可下载 Word/PDF/JSON 格式报告
''')

doc.add_page_break()

# 3. 技术栈选型
doc.add_heading('3. 技术栈选型', level=1)
tech_stack = [
    ('Python 3.10+', '主开发语言'),
    ('Streamlit', 'Web 前端框架，快速构建数据应用'),
    ('OpenAI SDK', '用于调用 DeepSeek API（兼容 OpenAI 接口）'),
    ('Plotly', '交互式图表库，用于绘制雷达图'),
    ('python-docx', 'Word 文档生成'),
    ('ReportLab', 'PDF 文档生成（支持中文字体）'),
    ('python-dotenv', '环境变量管理'),
]
table = doc.add_table(rows=1, cols=2)
table.style = 'Table Grid'
hdr_cells = table.rows[0].cells
hdr_cells[0].text = '技术/库'
hdr_cells[1].text = '用途'
for tech, usage in tech_stack:
    row = table.add_row().cells
    row[0].text = tech
    row[1].text = usage

doc.add_page_break()

# 4. 项目文件结构
doc.add_heading('4. 项目文件结构', level=1)
doc.add_paragraph('''
text_better/
├── .env                    # 环境变量（API Key）
├── .env.example            # 环境变量模板
├── .gitignore              # Git 忽略文件
├── requirements.txt        # Python 依赖
├── config.py               # 配置模块（API、评分维度）
├── prompt_template.py      # Prompt 模板管理
├── app.py                  # Streamlit 主程序
├── README.md               # 项目说明
└── QUICKSTART.md           # 快速开始指南
''')

doc.add_page_break()

# 5. 核心模块详解
doc.add_heading('5. 核心模块详解', level=1)

doc.add_heading('5.1 配置模块 (config.py)', level=2)
doc.add_paragraph('''
负责加载环境变量和定义系统配置：

• DEEPSEEK_API_KEY: 从 .env 文件读取 API 密钥
• DEEPSEEK_BASE_URL: API 基础地址，默认为 https://api.deepseek.com
• MODEL_NAME: 使用的模型名称 (deepseek-chat)
• SCORING_DIMENSIONS: 评分维度定义，包含名称、满分和描述
  - 遣词造句 (10分)
  - 逻辑与结构 (20分)
  - 内容与论证 (20分)
  - 风格与语气 (10分)
• ESSAY_TYPES: 支持的作文类型列表
''')

doc.add_heading('5.2 Prompt 模板模块 (prompt_template.py)', level=2)
doc.add_paragraph('''
核心函数：

1. get_system_prompt(essay_type)
   构建系统提示词，定义 AI 的角色和任务：
   - 角色：资深语文写作导师
   - 任务：审题分析 → 评分 → 点评 → 建议 → 范文重写
   - 约束：严格 JSON 格式输出、跑题扣分规则
   - 输出格式：定义 JSON Schema

2. get_user_prompt(essay_prompt, essay_title, essay_content)
   构建用户提示词，包含三部分内容：
   - 作文题目/材料要求
   - 学生拟定的文章标题
   - 文章正文

3. validate_essay_input(...)
   输入验证，检查各字段是否为空、正文是否过短
''')

doc.add_heading('5.3 主程序模块 (app.py)', level=2)
doc.add_paragraph('''
Streamlit 应用主入口，包含以下核心功能：

1. Session State 管理
   - current_result: 当前评分结果
   - current_title: 当前文章标题
   - history: 历史评分记录列表

2. API 调用与数据处理
   - call_deepseek_api(): 调用 LLM API 并解析 JSON
   - 自动清洗 Markdown 代码块标记

3. 报告生成
   - generate_word_report(): 生成 Word 文档
   - generate_pdf_report(): 生成 PDF 文档（使用 ReportLab）

4. 可视化
   - create_radar_chart(): 使用 Plotly 绘制雷达图

5. 界面渲染
   - display_results(): 展示评分卡片、纠错建议等
   - 侧边栏：设置、使用指南、历史记录
''')

doc.add_page_break()

# 6. 关键代码实现
doc.add_heading('6. 关键代码实现', level=1)

doc.add_heading('6.1 API 调用', level=2)
doc.add_paragraph('''
使用 OpenAI SDK 调用 DeepSeek API：

response = client.chat.completions.create(
    model=MODEL_NAME,
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    max_tokens=MAX_TOKENS,
    temperature=TEMPERATURE,
    response_format={"type": "json_object"}  # 强制 JSON 输出
)
''')

doc.add_heading('6.2 雷达图归一化', level=2)
doc.add_paragraph('''
由于各维度满分不同（10分或20分），需要归一化到统一比例：

for d in dimensions:
    score = scores.get(d, 0)
    max_score = SCORING_DIMENSIONS[d]["max_score"]
    normalized_scores.append((score / max_score) * 100)
''')

doc.add_heading('6.3 PDF 中文支持', level=2)
doc.add_paragraph('''
使用 ReportLab 并注册系统字体：

font_path = "C:/Windows/Fonts/simhei.ttf"
pdfmetrics.registerFont(TTFont("SimHei", font_path))
c.setFont("SimHei", 12)
''')

doc.add_page_break()

# 7. 部署指南
doc.add_heading('7. 部署指南', level=1)

doc.add_heading('7.1 本地运行', level=2)
doc.add_paragraph('''
1. 克隆项目
   git clone <repository_url>
   cd text_better

2. 安装依赖
   pip install -r requirements.txt

3. 配置环境变量
   复制 .env.example 为 .env，填入 DeepSeek API Key

4. 启动应用
   streamlit run app.py

5. 访问 http://localhost:8501
''')

doc.add_heading('7.2 生产部署建议', level=2)
doc.add_paragraph('''
• 使用 Docker 容器化部署
• 配置 Nginx 反向代理
• 使用环境变量管理敏感信息
• 考虑使用云服务（如阿里云、腾讯云）的函数计算
''')

doc.add_page_break()

# 8. 常见问题
doc.add_heading('8. 常见问题与解决方案', level=1)

issues = [
    ('JSON 解析失败', 'API 返回的内容被 Markdown 代码块包裹，代码中已增加自动清洗逻辑'),
    ('PDF 中文乱码', '使用 ReportLab 替代 FPDF，并注册 SimHei 或微软雅黑字体'),
    ('UI 出现白块', 'Streamlit 不支持 HTML div 与原生组件混合，已移除有问题的 div 包裹'),
    ('下载后页面刷新', '使用 session_state 保存评分结果，防止页面重置'),
]
for q, a in issues:
    doc.add_paragraph(f'问题：{q}', style='List Bullet')
    doc.add_paragraph(f'解决：{a}')

doc.add_page_break()

# 9. 未来迭代方向
doc.add_heading('9. 未来迭代方向', level=1)
doc.add_paragraph('''
• 持久化存储：将历史记录保存到数据库或本地文件
• 多模型支持：接入 OpenAI GPT、Claude 等模型
• 批量评分：支持上传多篇作文批量处理
• 用户系统：增加登录/注册，支持个人评分历史管理
• 评分校准：通过人工标注数据微调评分标准
• 移动端适配：优化响应式布局
''')

doc.add_paragraph('')
doc.add_paragraph('—— 文档结束 ——').alignment = WD_ALIGN_PARAGRAPH.CENTER

# 保存
doc.save(r'd:\Users\3392\Desktop\lx\ai\text_better\AI作文评分系统技术文档.docx')
print("文档已生成！")
