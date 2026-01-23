# AI作文评分助手 📝

基于 **DeepSeek API** 和 **Streamlit** 的智能作文评分与提升建议系统。

## ✨ 功能特点

- 🎯 **四维评分体系**: 词汇语法、逻辑结构、内容论证、风格语气
- 🔍 **智能纠错**: 自动识别语法错误、拼写错误和表达不当
- 💡 **提升建议**: 提供3-5条具体可执行的修改建议
- ✍️ **范文重写**: 展示大师级的段落重写示例
- 📊 **可视化展示**: 雷达图直观展示各维度评分
- 🎨 **精美界面**: 现代化UI设计,操作简单流畅

## 🚀 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置API密钥

复制环境变量模板:

```bash
copy .env.example .env
```

编辑 `.env` 文件,填入您的DeepSeek API密钥:

```env
DEEPSEEK_API_KEY=your-deepseek-api-key-here
```

> 💡 获取API密钥: 访问 [DeepSeek开放平台](https://platform.deepseek.com/) 注册并获取API密钥

### 3. 运行应用

```bash
streamlit run app.py
```

应用将在浏览器中自动打开,默认地址: `http://localhost:8501`

## 📖 使用指南

1. **选择作文类型**: 在左侧边栏选择作文类型(通用/议论文/记叙文/托福等)
2. **输入题目**: 在主界面填写作文题目
3. **粘贴内容**: 将作文内容粘贴到文本框(至少50字)
4. **开始评分**: 点击"开始评分"按钮
5. **查看结果**: 
   - 查看总分和各维度评分
   - 阅读雷达图了解强弱项
   - 查看纠错列表
   - 学习提升建议
   - 参考范文重写

## 📊 评分维度说明

| 维度 | 满分 | 评分标准 |
|------|------|----------|
| 词汇与语法 | 10分 | 拼写错误、语法漏洞、词汇丰富度 |
| 逻辑与结构 | 10分 | 论点清晰、段落过渡、中心句 |
| 内容与论证 | 10分 | 论据充分、切题、深度 |
| 风格与语气 | 10分 | 符合文体要求 |
| **总分** | **40分** | 四项之和 |

## 🏗️ 项目结构

```
text_better/
├── app.py                 # 主应用程序
├── config.py              # 配置管理
├── prompt_template.py     # Prompt模板
├── requirements.txt       # 项目依赖
├── .env.example          # 环境变量模板
├── .env                  # 环境变量(需自行创建)
└── README.md             # 项目说明
```

## 🛠️ 技术栈

- **前端框架**: Streamlit 1.31+
- **AI模型**: DeepSeek Chat
- **API调用**: OpenAI SDK (兼容DeepSeek)
- **数据可视化**: Plotly
- **环境管理**: python-dotenv

## 🔧 配置说明

### 环境变量

| 变量名 | 说明 | 默认值 |
|--------|------|--------|
| DEEPSEEK_API_KEY | DeepSeek API密钥 | 必填 |
| DEEPSEEK_BASE_URL | API基础URL | https://api.deepseek.com |

### 模型参数

可在 `config.py` 中调整:

- `MODEL_NAME`: 模型名称 (默认: deepseek-chat)
- `MAX_TOKENS`: 最大输出长度 (默认: 4000)
- `TEMPERATURE`: 温度参数 (默认: 0.7)

## 📝 支持的作文类型

- 通用作文
- 议论文
- 记叙文
- 说明文
- 应用文
- 托福作文
- 考研作文
- 高考作文

## ❓ 常见问题

**Q: API调用失败怎么办?**  
A: 检查网络连接、API密钥是否正确、账户余额是否充足

**Q: 评分结果不准确?**  
A: 选择正确的作文类型,确保作文内容完整清晰

**Q: 能否离线使用?**  
A: 本系统依赖DeepSeek API,需要网络连接

## 🚀 未来规划

- [ ] 历史评分记录功能
- [ ] 作文对比分析
- [ ] PDF评分报告导出
- [ ] 英文作文支持
- [ ] 移动端适配

## 📄 许可证

MIT License

## 🙏 致谢

- DeepSeek 提供强大的AI能力
- Streamlit 提供优雅的Web框架
- Plotly 提供精美的可视化组件

---

**Made with ❤️ by AI Assistant**
