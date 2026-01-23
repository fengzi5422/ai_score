import os
from dotenv import load_dotenv

# 加载环境变量
load_dotenv()

# API配置
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_BASE_URL = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")

# 模型配置
MODEL_NAME = "deepseek-chat"
MAX_TOKENS = 4000
TEMPERATURE = 0.7

# 评分维度定义
SCORING_DIMENSIONS = {
    "vocabulary": {
        "name": "遣词造句",
        "name_en": "Word Choice & Phrasing",
        "max_score": 10,
        "description": "用词精准、句式通顺、修辞手法运用"
    },
    "logic": {
        "name": "逻辑与结构",
        "name_en": "Logic & Structure",
        "max_score": 20,
        "description": "论点清晰、段落过渡、中心句"
    },
    "content": {
        "name": "内容与论证",
        "name_en": "Content & Argument",
        "max_score": 20,
        "description": "论据充分、切题、深度"
    },
    "style": {
        "name": "风格与语气",
        "name_en": "Style & Tone",
        "max_score": 10,
        "description": "符合文体要求"
    }
}

# 作文类型
ESSAY_TYPES = [
    "通用作文",
    "议论文",
    "记叙文",
    "说明文",
    "应用文",
    "托福作文",
    "考研作文",
    "高考作文"
]
