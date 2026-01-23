# 快速启动指南

本指南帮助您快速配置并运行AI作文评分助手。

## 📋 前置要求

- Python 3.8 或更高版本
- DeepSeek API 密钥

## 🚀 启动步骤

### 1️⃣ 安装依赖

打开终端或命令提示符，进入项目目录：

```bash
cd d:\Users\3392\Desktop\lx\ai\text_better
```

安装所需的Python包：

```bash
pip install -r requirements.txt
```

### 2️⃣ 配置API密钥

**方法一：创建 .env 文件（推荐）**

1. 复制 `.env.example` 文件并重命名为 `.env`：
   ```bash
   copy .env.example .env
   ```

2. 用文本编辑器打开 `.env` 文件

3. 将 `your-deepseek-api-key-here` 替换为您的真实API密钥：
   ```env
   DEEPSEEK_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxx
   ```

4. 保存文件

**方法二：使用系统环境变量**

在Windows PowerShell中：
```powershell
$env:DEEPSEEK_API_KEY="sk-xxxxxxxxxxxxxxxxxxxxxxxx"
```

### 3️⃣ 获取DeepSeek API密钥

1. 访问 [DeepSeek开放平台](https://platform.deepseek.com/)
2. 注册/登录账号
3. 进入"API密钥"页面
4. 点击"创建新密钥"
5. 复制生成的密钥（格式如：sk-xxxxx）

### 4️⃣ 启动应用

运行以下命令启动Streamlit应用：

```bash
streamlit run app.py
```

应用将自动在浏览器中打开，默认地址：`http://localhost:8501`

## ✅ 验证安装

启动成功后，您应该看到：

- ✅ 浏览器自动打开应用页面
- ✅ 页面标题：**📝 AI作文评分助手**
- ✅ 左侧边栏显示配置选项
- ✅ 无API密钥错误提示

## 🧪 测试输入

使用以下示例快速测试系统：

**作文题目：**
```
我的梦想
```

**作文内容：**
```
每个人都有自己的梦想，我的梦想是成为一名科学家。从小我就对科学充满了好奇，喜欢探索未知的世界。

在我看来，科学家是推动人类进步的重要力量。他们通过不断的研究和实验，解决了许多困扰人类的难题，让我们的生活变得更加美好。我希望有一天，我也能为人类的进步贡献自己的力量。

为了实现这个梦想，我现在努力学习各科知识，特别是数学和物理。我知道成为科学家的路很长，但我相信只要坚持不懈，梦想就一定能够实现。
```

点击"开始评分"，等待几秒钟即可看到评分结果。

## ❓ 常见问题

**Q1: 提示"未配置DeepSeek API密钥"？**

A: 检查 `.env` 文件是否正确创建，密钥是否正确填写。

**Q2: 显示"API调用失败"？**

A: 可能的原因：
- API密钥无效或过期
- 网络连接问题
- DeepSeek服务暂时不可用
- 账户余额不足

**Q3: 安装依赖时报错？**

A: 确保Python版本 ≥ 3.8，尝试升级pip：
```bash
pip install --upgrade pip
```

**Q4: 如何关闭应用？**

A: 在终端按 `Ctrl + C` 停止运行。

## 🎯 下一步

- 阅读完整的 [README.md](README.md) 了解所有功能
- 尝试不同类型的作文评分
- 调整 `config.py` 中的模型参数

---

**祝您使用愉快！** 🎉
