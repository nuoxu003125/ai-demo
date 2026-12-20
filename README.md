# AI 应用演示仓库

本仓库包含两个基于 Streamlit 和智谱AI（GLM-4-Flash）的演示应用。

## 1. 简历匹配分析助手（app.py）

基于简历与岗位JD输出匹配分数、缺失关键词和总结。

- 在线体验：https://ai-demo-fuadkt28uuqm7s8xrvvqt8.streamlit.app/
- 本地运行：`streamlit run app.py`

## 2. 简易 RAG 问答助手（rag_app.py）

文本切块 → 关键词检索 Top3 → 拼进提示词 → 大模型基于资料回答。

- 在线体验：https://ai-demo-n58r7piztg7u8lwpjr4jgc.streamlit.app/
- 本地运行：`streamlit run rag_app.py`

## 通用配置

- 依赖安装：`pip install -r requirements.txt`
- 使用模型：智谱AI `glm-4-flash`（需在页面左侧填入自己的 API Key）
