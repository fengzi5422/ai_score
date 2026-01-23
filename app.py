"""
作文评分系统 - 基于 DeepSeek API 和 Streamlit
"""

import streamlit as st
import json
import os
import io
import re
from datetime import datetime
from openai import OpenAI
import plotly.graph_objects as go
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

from config import (
    DEEPSEEK_API_KEY, 
    DEEPSEEK_BASE_URL, 
    MODEL_NAME, 
    MAX_TOKENS, 
    TEMPERATURE,
    SCORING_DIMENSIONS,
    ESSAY_TYPES
)
from prompt_template import get_system_prompt, get_user_prompt, validate_essay_input

# 页面配置
st.set_page_config(
    page_title="AI作文评分助手",
    page_icon="✍️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Session State 初始化 ---
if 'current_result' not in st.session_state:
    st.session_state.current_result = None
if 'current_title' not in st.session_state:
    st.session_state.current_title = ""
if 'current_essay' not in st.session_state:
    st.session_state.current_essay = ""
if 'history' not in st.session_state:
    st.session_state.history = []  # 列表，存储 {"title": ..., "timestamp": ..., "result": ...}

# 自定义CSS样式
st.markdown("""
<style>
    /* 全局背景 */
    .stApp {
        background-color: #f8f9fa;
        background-image: linear-gradient(135deg, #f5f7fa 0%, #e4e8f0 100%);
    }
    
    /* 标题样式 */
    .main-title {
        font-family: 'Helvetica Neue', sans-serif;
        font-size: 3rem;
        font-weight: 800;
        text-align: center;
        background: -webkit-linear-gradient(45deg, #2b5876, #4e4376);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        padding-top: 1rem;
    }
    .subtitle {
        text-align: center;
        color: #6c757d;
        font-size: 1.1rem;
        margin-bottom: 2rem;
        font-weight: 300;
    }
    
    /* 通用卡片样式 */
    .result-card {
        background: white;
        padding: 1.5rem;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.05);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
        margin-bottom: 1.5rem;
        border: 1px solid rgba(0,0,0,0.02);
    }
    .result-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 10px 30px rgba(0,0,0,0.1);
    }
    
    /* 总分卡片 */
    .score-card {
        background: linear-gradient(120deg, #6a11cb 0%, #2575fc 100%);
        color: white;
        text-align: center;
        padding: 2rem;
        border-radius: 20px;
        box-shadow: 0 10px 30px rgba(37, 117, 252, 0.3);
        margin-bottom: 2rem;
    }
    .score-label {
        font-size: 1.2rem;
        opacity: 0.9;
        text-transform: uppercase;
        letter-spacing: 2px;
    }
    .score-number {
        font-size: 5rem;
        font-weight: 800;
        line-height: 1.2;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
    }
    .score-max {
        font-size: 1rem;
        opacity: 0.8;
    }
    
    /* 装饰性分割线 */
    .star-divider {
        text-align: center;
        color: #b0b0b0;
        margin: 20px 0;
        font-size: 1.2rem;
        letter-spacing: 10px;
    }
    
    /* 维度评分条 */
    .dimension-row {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 12px 0;
        border-bottom: 1px solid #f0f0f0;
    }
    .dimension-row:last-child {
        border-bottom: none;
    }
    .dimension-name {
        font-weight: 600;
        color: #2c3e50;
        font-size: 1.1rem;
    }
    .dimension-val {
        font-weight: bold;
        color: #2575fc;
        font-size: 1.2rem;
    }
    
    /* 纠错与建议 */
    .highlight-section {
        border-left: 5px solid #ffc107;
        background: #fff9e6;
        padding: 1.5rem;
        border-radius: 0 12px 12px 0;
        margin: 1rem 0;
    }
    .correction-item {
        background: white;
        border: 1px solid #eee;
        border-radius: 8px;
        padding: 1rem;
        margin-bottom: 0.8rem;
    }
    .suggestion-item {
        background: #e8f4fc;
        color: #0c5460;
        padding: 1rem;
        border-radius: 10px;
        margin-bottom: 0.8rem;
        border-left: 4px solid #17a2b8;
    }
    
    /* 重写部分 */
    .rewrite-box {
        background: #fdfdfe;
        border: 2px dashed #a3d2ca;
        padding: 1.5rem;
        border-radius: 12px;
    }
    
    /* 历史记录条目 */
    .history-item {
        padding: 8px 12px;
        margin: 4px 0;
        border-radius: 8px;
        background: #f0f2f6;
        cursor: pointer;
        transition: background 0.2s;
    }
    .history-item:hover {
        background: #e0e5eb;
    }
</style>
""", unsafe_allow_html=True)


def initialize_api_client():
    """初始化DeepSeek API客户端"""
    if not DEEPSEEK_API_KEY:
        st.error("❌ 未配置DeepSeek API密钥！请在 `.env` 文件中设置 `DEEPSEEK_API_KEY`")
        st.stop()
    
    try:
        client = OpenAI(
            api_key=DEEPSEEK_API_KEY,
            base_url=DEEPSEEK_BASE_URL
        )
        return client
    except Exception as e:
        st.error(f"❌ API客户端初始化失败: {str(e)}")
        st.stop()


def call_deepseek_api(client, essay_type: str, essay_prompt: str, essay_title: str, essay_content: str):
    """调用DeepSeek API进行作文评分"""
    system_prompt = get_system_prompt(essay_type)
    user_prompt = get_user_prompt(essay_prompt, essay_title, essay_content)
    
    try:
        response = client.chat.completions.create(
            model=MODEL_NAME,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=MAX_TOKENS,
            temperature=TEMPERATURE,
            response_format={"type": "json_object"}
        )
        
        result_text = response.choices[0].message.content
        
        if not result_text or not result_text.strip():
            st.error("❌ API返回了空内容。")
            return None

        result_text = result_text.strip()
        if result_text.startswith("```"):
            result_text = re.sub(r"^```[a-zA-Z]*\n", "", result_text)
            result_text = re.sub(r"\n```$", "", result_text)
            result_text = result_text.strip()

        result = json.loads(result_text)
        return result
    
    except json.JSONDecodeError as e:
        st.error(f"❌ JSON解析失败: {str(e)}")
        with st.expander("查看原始响应内容 (用于调试)", expanded=True):
            st.code(repr(result_text), language="python")
        return None
    except Exception as e:
        st.error(f"❌ API调用失败: {str(e)}")
        return None


def generate_word_report(result, title, essay):
    """生成Word评分报告"""
    doc = Document()
    doc.add_heading(f'作文评分报告：{title}', 0)
    
    scores = result.get("scores", {})
    doc.add_heading(f'总分：{scores.get("total", 0)} / 60', level=1)
    
    table = doc.add_table(rows=1, cols=2)
    table.style = 'Table Grid'
    hdr_cells = table.rows[0].cells
    hdr_cells[0].text = '维度'
    hdr_cells[1].text = '得分'
    
    for dim_key, dim_info in SCORING_DIMENSIONS.items():
        row_cells = table.add_row().cells
        row_cells[0].text = dim_info['name']
        row_cells[1].text = f"{scores.get(dim_key, 0)} / {dim_info['max_score']}"
        
    doc.add_paragraph("\n")
    doc.add_heading('综合点评', level=1)
    doc.add_paragraph(result.get("review", ""))
    
    if "corrections" in result and result["corrections"]:
        doc.add_heading('纠错建议', level=1)
        for cor in result["corrections"]:
            p = doc.add_paragraph()
            p.add_run(f"原文：{cor.get('original', '')}").font.strike = True
            doc.add_paragraph(f"修改：{cor.get('correction', '')}")
            doc.add_paragraph(f"原因：{cor.get('reason', '')}")
            doc.add_paragraph("-" * 20)
            
    if "suggestions" in result and result["suggestions"]:
        doc.add_heading('提升建议', level=1)
        for i, sugg in enumerate(result["suggestions"], 1):
            doc.add_paragraph(f"{i}. {sugg}")

    bio = io.BytesIO()
    doc.save(bio)
    return bio.getvalue()


def generate_pdf_report(result, title, essay):
    """生成PDF评分报告 (使用ReportLab支持中文)"""
    bio = io.BytesIO()
    c = canvas.Canvas(bio, pagesize=A4)
    width, height = A4
    
    font_path = "C:/Windows/Fonts/simhei.ttf"
    font_name = "SimHei"
    
    if not os.path.exists(font_path):
        font_path = "C:/Windows/Fonts/msyh.ttc"
        font_name = "MsYaHei"
        
    if os.path.exists(font_path):
        try:
            pdfmetrics.registerFont(TTFont(font_name, font_path))
            c.setFont(font_name, 16)
        except:
            c.setFont("Helvetica", 16)
            font_name = "Helvetica"
    else:
        c.setFont("Helvetica", 16)
        font_name = "Helvetica"

    c.drawString(50, height - 50, f"评分报告: {title}")
    
    scores = result.get("scores", {})
    c.setFont(font_name, 14)
    c.drawString(50, height - 80, f"总分: {scores.get('total', 0)} / 60")
    
    y = height - 110
    c.setFont(font_name, 12)
    for dim_key, dim_info in SCORING_DIMENSIONS.items():
        c.drawString(50, y, f"{dim_info['name']}: {scores.get(dim_key, 0)} / {dim_info['max_score']}")
        y -= 20
        
    y -= 20
    
    def draw_wrapped_text(c, text, x, y, max_width, line_height):
        if not text: return y
        start = 0
        while start < len(text):
            end = start + 35 
            line = text[start:end]
            c.drawString(x, y, line)
            y -= line_height
            start = end
            if y < 50:
                c.showPage()
                c.setFont(font_name, 12)
                y = height - 50
        return y

    c.drawString(50, y, "综合点评:")
    y -= 20
    y = draw_wrapped_text(c, result.get("review", ""), 50, y, 500, 15)
    y -= 20
    
    if "suggestions" in result:
        c.drawString(50, y, "提升建议:")
        y -= 20
        for i, sugg in enumerate(result["suggestions"], 1):
            y = draw_wrapped_text(c, f"{i}. {sugg}", 50, y, 500, 15)
            y -= 5

    c.save()
    return bio.getvalue()


def create_radar_chart(scores: dict):
    """创建评分雷达图"""
    dimensions = list(SCORING_DIMENSIONS.keys())
    dimension_names = [SCORING_DIMENSIONS[d]["name"] for d in dimensions]
    
    normalized_scores = []
    raw_scores = []
    
    for d in dimensions:
        score = scores.get(d, 0)
        max_score = SCORING_DIMENSIONS[d]["max_score"]
        raw_scores.append(score)
        normalized_scores.append((score / max_score) * 100)
    
    normalized_scores.append(normalized_scores[0])
    dimension_names_plot = dimension_names + [dimension_names[0]]
    raw_scores_plot = raw_scores + [raw_scores[0]]
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatterpolar(
        r=normalized_scores,
        theta=dimension_names_plot,
        fill='toself',
        name='Result',
        hoverinfo='text',
        text=[f"{n}: {s}" for n, s in zip(dimension_names_plot, raw_scores_plot)],
        line=dict(color='#2575fc', width=3),
        fillcolor='rgba(37, 117, 252, 0.2)',
        marker=dict(size=8, color='#6a11cb')
    ))
    
    fig.update_layout(
        polar=dict(
            radialaxis=dict(visible=False, range=[0, 100]),
            angularaxis=dict(tickfont=dict(size=14, color='#2c3e50')),
            bgcolor='white'
        ),
        showlegend=False,
        height=350,
        margin=dict(l=40, r=40, t=20, b=20),
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)'
    )
    
    return fig


def display_results(result: dict, title: str, essay: str):
    """展示评分结果"""
    scores = result.get("scores", {})
    total_score = scores.get("total", 0)
    
    st.markdown(f"""
    <div class="score-card">
        <div class="score-label">总分</div>
        <div class="score-number">{total_score}</div>
        <div class="score-max">满分 60 分</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="star-divider">✦ ✦ ✦</div>', unsafe_allow_html=True)
    
    col_chart, col_details = st.columns([1.2, 0.8])
    
    with col_chart:
        st.subheader("📊 能力雷达")
        fig = create_radar_chart(scores)
        st.plotly_chart(fig, use_container_width=True)
        
    with col_details:
        st.subheader("📑 细项得分")
        for dim_key, dim_info in SCORING_DIMENSIONS.items():
            score = scores.get(dim_key, 0)
            percentage = (score / dim_info['max_score']) * 100
            st.markdown(f"""
            <div class="dimension-row">
                <span class="dimension-name">{dim_info['name']}</span>
                <span class="dimension-val">{score}<span style="font-size:0.8rem;color:#999;">/{dim_info['max_score']}</span></span>
            </div>
            <div style="background:#eee;height:6px;border-radius:3px;margin-bottom:15px;">
                <div style="background:linear-gradient(90deg, #6a11cb, #2575fc);width:{percentage}%;height:100%;border-radius:3px;"></div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="star-divider">✦ ✦ ✦</div>', unsafe_allow_html=True)

    st.subheader("✨ 综合点评")
    
    if "highlights" in result and result["highlights"]:
        st.markdown(f"""
        <div class="highlight-section">
            <strong>🌟 亮点：</strong> {result['highlights']}
        </div>
        """, unsafe_allow_html=True)
        
    st.write(result.get("review", "暂无点评"))
    
    col_correct, col_suggest = st.columns(2)
    
    with col_correct:
        st.subheader("🔍 纠错台")
        if "corrections" in result and result["corrections"]:
            for i, correction in enumerate(result["corrections"], 1):
                st.markdown(f"""
                <div class="correction-item">
                    <div style="color:#d9534f;text-decoration:line-through;">{correction.get('original', '')}</div>
                    <div style="color:#28a745;font-weight:bold;">➥ {correction.get('correction', '')}</div>
                    <div style="font-size:0.85rem;color:#6c757d;margin-top:5px;">💡 {correction.get('reason', '')}</div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("🎉 太棒了！文中没有发现明显的语法或拼写错误。")

    with col_suggest:
        st.subheader("💡 提升锦囊")
        if "suggestions" in result and result["suggestions"]:
            for i, suggestion in enumerate(result["suggestions"], 1):
                st.markdown(f"""
                <div class="suggestion-item">
                    <strong>{i}.</strong> {suggestion}
                </div>
                """, unsafe_allow_html=True)
    
    st.markdown('<div class="star-divider">✦ ✦ ✦</div>', unsafe_allow_html=True)
    
    if "better_version" in result and result["better_version"]:
        better = result["better_version"]
        st.subheader("✍️ 大师重写")
        
        st.markdown(f"""
        <div class="rewrite-box">
            <p><strong>🥀 原段落:</strong></p>
            <p style="color: #666; font-style: italic;">"{better.get('original_paragraph', '')}"</p>
            <div style="text-align:center;margin:15px 0;color:#ccc;">⬇️ 升格展示 ⬇️</div>
            <p><strong>🌹 重写后:</strong></p>
            <p style="color: #2c3e50; font-weight: 500; font-size: 1.05rem;">"{better.get('rewritten_paragraph', '')}"</p>
            <hr style="margin:15px 0;border-top:1px dashed #ddd;">
            <p><strong>🚀 改进思路:</strong> <span style="color:#0056b3;">{better.get('improvement_notes', '')}</span></p>
        </div>
        """, unsafe_allow_html=True)
        
    # 下载区
    st.subheader("📥 导出报告")
    d_col1, d_col2, d_col3 = st.columns(3)
    
    with d_col1:
        try:
            word_data = generate_word_report(result, title, essay)
            st.download_button(
                label="📄 下载 Word 报告",
                data=word_data,
                file_name=f"Report_{title[:10]}.docx",
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                use_container_width=True
            )
        except Exception as e:
            st.error(f"Word生成失败: {e}")

    with d_col2:
        try:
            if os.path.exists("C:/Windows/Fonts/simhei.ttf") or os.path.exists("C:/Windows/Fonts/msyh.ttc"):
                pdf_data = generate_pdf_report(result, title, essay)
                st.download_button(
                    label="📑 下载 PDF 报告",
                    data=bytes(pdf_data),
                    file_name=f"Report_{title[:10]}.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )
            else:
                st.warning("⚠️ 服务器缺少中文字体，PDF导出不可用")
        except Exception as e:
            st.error(f"PDF生成失败: {e}")

    with d_col3:
        json_data = json.dumps(result, ensure_ascii=False, indent=2)
        st.download_button(
            label="⚙️ 下载 JSON 数据",
            data=json_data,
            file_name=f"Report_{title[:10]}.json",
            mime="application/json",
            use_container_width=True
        )


def clear_current_result():
    """清除当前评分结果"""
    st.session_state.current_result = None
    st.session_state.current_title = ""
    st.session_state.current_essay = ""


def load_history_item(index):
    """加载历史记录条目"""
    if 0 <= index < len(st.session_state.history):
        item = st.session_state.history[index]
        st.session_state.current_result = item["result"]
        st.session_state.current_title = item["title"]
        st.session_state.current_essay = item.get("essay", "")


def main():
    """主程序"""
    
    client = initialize_api_client()
    
    # --- 侧边栏 ---
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/google-docs--v1.png", width=60)
        st.title("设置中心")
        
        essay_type = st.selectbox(
            "选择文体",
            options=ESSAY_TYPES,
            index=0
        )
        st.divider()
        
        st.markdown("### 📘 使用指南")
        st.info("""
        1. **输入考题/材料**
        2. **填写文章标题**
        3. **粘贴正文**
        4. **点击评分**
        """)
        
        st.divider()
        st.markdown("### ℹ️ 评分标准 (满分60)")
        for dim_info in SCORING_DIMENSIONS.values():
            st.caption(f"**{dim_info['name']}** ({dim_info['max_score']}分)")
        
        # --- 历史记录区 ---
        st.divider()
        with st.expander("📜 历史记录", expanded=False):
            if st.session_state.history:
                for i, item in enumerate(reversed(st.session_state.history)):
                    real_index = len(st.session_state.history) - 1 - i
                    score = item["result"].get("scores", {}).get("total", "?")
                    if st.button(f"📄 {item['title'][:15]}... ({score}分)", key=f"history_{real_index}", use_container_width=True):
                        load_history_item(real_index)
                        st.rerun()
            else:
                st.caption("暂无历史记录")
            
        st.divider()
        st.caption("powered by DeepSeek")
    
    # --- 主区域标题与新的评分按钮 ---
    header_col1, header_col2 = st.columns([5, 1])
    with header_col1:
        st.markdown('<div class="main-title">AI 作文评分大师</div>', unsafe_allow_html=True)
        st.markdown('<div class="subtitle">智能批改 · 深度润色 · 写作私教</div>', unsafe_allow_html=True)
    with header_col2:
        # 只有在有结果时才显示"新的评分"按钮
        if st.session_state.current_result is not None:
            if st.button("🆕 新的评分", use_container_width=True):
                clear_current_result()
                st.rerun()
    
    # --- 如果有当前结果，直接显示结果 ---
    if st.session_state.current_result is not None:
        display_results(st.session_state.current_result, st.session_state.current_title, st.session_state.current_essay)
    else:
        # --- 没有结果时，显示输入表单 ---
        st.markdown("### 1️⃣ 作文题目 / 材料要求")
        essay_prompt = st.text_area(
            label="作文题目",
            placeholder="例如：阅读下面的材料，根据要求写作...\n材料内容：...",
            height=100,
            label_visibility="collapsed"
        )

        st.markdown("### 2️⃣ 文章标题")
        essay_title = st.text_input(
            label="文章标题",
            placeholder="在此输入你拟定的标题...",
            label_visibility="collapsed"
        )

        st.markdown("### 3️⃣ 作文正文")
        essay_content = st.text_area(
            label="正文内容",
            placeholder="在此处粘贴或输入您的作文，建议分段...",
            height=350,
            label_visibility="collapsed"
        )
        
        st.markdown('<div class="star-divider">✦ ✦ ✦</div>', unsafe_allow_html=True)
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            submit_button = st.button("✨ 立即智能批改", type="primary", use_container_width=True)
        
        if submit_button:
            is_valid, error_msg = validate_essay_input(essay_prompt, essay_title, essay_content)
            if not is_valid:
                st.warning(f"⚠️ {error_msg}")
            else:
                with st.spinner("🧠 AI正在深度分析文章与题目的契合度..."):
                    result = call_deepseek_api(client, essay_type, essay_prompt, essay_title, essay_content)
                    if result:
                        # 保存到 session_state
                        st.session_state.current_result = result
                        st.session_state.current_title = essay_title
                        st.session_state.current_essay = essay_content
                        
                        # 添加到历史记录
                        st.session_state.history.append({
                            "title": essay_title,
                            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                            "result": result,
                            "essay": essay_content
                        })
                        
                        st.success("✅ 分析完成！")
                        st.balloons()
                        st.rerun()  # 重新运行以显示结果

if __name__ == "__main__":
    main()
