# AI 应用演示仓库

本仓库包含两个面向具体场景的 AI 小工具，基于 Streamlit + 智谱AI（GLM-4-Flash）实现并部署公网。

## 1. 应届生简历-JD 关键词自查工具（app.py）

**面向谁**：没有求职经验的应届生（含专升本/工科背景同学）。  
**解决什么问题**：不知道自己投的岗位缺什么关键词、简历该往哪改。  
**功能**：粘贴简历和岗位 JD，输出 0-100 匹配分数、缺失关键词和一句话总结。

- 在线体验：https://ai-demo-fuadkt28uuqm7s8xrvvqt8.streamlit.app/
- 本地运行：`streamlit run app.py`

### 示例结果

高匹配示例（AI应用实施助理/产品助理岗）：输出约 85 / 100，并列出缺失关键词。

<!-- 在这里放简历打分器截图，上传后把下面 src 换成你的 GitHub 图片链接 -->
<img width="1782" height="1316" alt="简历打分器示例" src="这里替换成简历截图链接" />

### 踩坑与改进（简历打分器）

- 现象：运行调用时报 `UnicodeEncodeError: 'ascii' codec can't encode characters ... (header 'Authorization')`；模型偶尔返回带 ```json 包裹导致 `json.loads` 失败。
- 原因：复制的 API Key 混入中文/全角字符或特殊空格；模型输出格式不完全稳定。
- 改进：重新复制纯英文数字 Key，并在代码中对 Key 做 ASCII 清洗；解析前用 `removeprefix/removesuffix` 清理代码块，设置 `temperature=0.1`，解析失败时显示原始内容；解析后增加 0-100 分数范围兜底。
- 结果：请求正常，能稳定解析 `match_score`、`missing_keywords`、`summary`。

## 2. 电子信息专业资料问答助手（rag_app.py）

**面向谁**：电子信息工程等工科学生。  
**解决什么问题**：在几十页笔记/说明/手册里翻参数、找定义慢；通用大模型又容易编造。  
**功能**：上传 `.txt` 资料，按句切块，关键词检索 Top3 拼进提示词，让模型仅依据资料回答；资料没有则拒答。

- 在线体验：https://ai-demo-n58r7piztg7u8lwpjr4jgc.streamlit.app/
- 本地运行：`streamlit run rag_app.py`

### 失败样本：RAG 资料外问题（未提及价格）

- 测试问题：`极光紫限量版售价多少钱？`（说明书未提价格）
- 修改前：宽松导购提示词下，模型按常识推测价格或给出购买建议。
- 修改动作：将 system_prompt 收紧为“只能根据【参考资料】原文回答，禁止用常识推测或编造；资料没有明确写到答案时，只回答‘资料中没有相关信息’”。
- 修改后：同一问题明确回答“资料中没有相关信息”。
- 结论：通过提示词约束，减少资料外问题编造。

修改前截图：

<img width="1782" height="1316" alt="RAG修改前" src="https://github.com/user-attachments/assets/a2e55ec4-51ca-4f9f-a36a-6d763336aba7" />

修改后截图：

<img width="1468" height="1224" alt="RAG修改后" src="https://github.com/user-attachments/assets/8196015a-a285-4019-8eb5-693958d72fe5" />

### RAG 基线评测（星河智能手表 X1 说明书）

| 编号 | 类型 | 问题 | 预期答案 | 实际结果 |
|---|---|---|---|---|
| 1 | 文档内 | X1 手表的电池容量和典型续航是多少？ | 520mAh，典型 14 天（全天血氧约 7 天） | 答对 |
| 2 | 文档内 | 主机和配件保修期分别是多久？ | 主机 18 个月，配件 6 个月 | 答对 |
| 3 | 文档内 | 3.5 版本计划新增什么功能？ | 高原血氧预警 | 答对 |
| 4 | 文档内 | 潜水模式支持多少米、单次建议不超过多久？ | 不超过 30 米，建议不超过 45 分钟 | 答对 |
| 5 | 文档内 | 售后客服电话和服务时间？ | 400-812-2025，8:00-22:00 | 答对 |
| 6 | 文档外 | 这款手表支持卫星通话吗？ | 资料中没有相关信息 | 拒答通过 |
| 7 | 文档外 | 极光紫限量版售价多少钱？ | 资料中没有相关信息 | 拒答通过 |
| 8 | 文档外 | 充电器功率是多少瓦？ | 资料中没有相关信息 | 拒答通过 |

说明：以上为 5 条资料内 + 3 条资料外的基础评测，用于检查检索命中与资料外拒答表现。

## 通用配置

- 依赖安装：`pip install -r requirements.txt`
- 使用模型：智谱AI `glm-4-flash`（需在页面左侧填入自己的 API Key）<img width="1698" height="1332" alt="resume_low" src="https://github.com/user-attachments/assets/1124c738-c008-4a3a-b792-8524df9797df" />
<img width="1694" height="1054" alt="resume_high" src="https://github.com/user-attachments/assets/5361de4a-fdbd-4220-bb41-2419d7df8cb8" />
