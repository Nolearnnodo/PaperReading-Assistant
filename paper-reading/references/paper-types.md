# 对话式快读的二级标题

本页的十二个标题仅适用于对话式快读。书面报告只查主类型对应条目，以各自的 template 为准。

以原文最主要的贡献选定下列一种主类型，沿用读前评估的判断。若快读证据足以纠正分类，在第五部分的重评中简述理由。混合型只附一个确有独立贡献的次类型，不因论文做了常规实验就加实证标签。仅用主类型的十二个标题，将次要贡献放进对应小节。

下列每组均为完整的二级标题清单。逐行将编号和中英文标题放在对应的一级标题下，按 `### 1.1 Motivation｜研究动机` 的格式写出，并在每个标题下填正文。不要把整张表复制到回答中。四个固定位置跨类型复用，1.1 讲动机，2.1 讲洞察，4.1 做独立评价，4.2 给科研启发。

无新模型、算法或实验的论文，按对应类型说明实际结构、步骤与证据，必要时用一句话交代不适用的原因。未披露的细节标明缺口，不能虚构。

## Methodology（方法创新型）

从旧方法的一次失败切入。讲清训练与推理各做什么，区分模型、工具和环境，再沿同一示例说明运行过程。对齐基线预算，核查消融能否支持机制解释。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Problem Definition｜问题定义 |
| 1.3 | Research Gap｜研究缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Methodology｜方法原理 |
| 2.3 | Model Architecture｜模型架构 |
| 2.4 | Algorithm｜算法流程 |
| 2.5 | Innovation｜核心创新 |
| 3.1 | Experimental Setup｜实验设置 |
| 3.2 | Main Results｜主要实验结果 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## Survey（综述型）

先说明分类标准，再说明路线之间的关系和演化。核查检索范围、截止日、纳入规则与统计分母。区分文献统计、被引工作的结果和作者的新增实证。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Scope & Definition｜范围与定义 |
| 1.3 | Survey Gap｜既有综述的缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Taxonomy｜分类体系 |
| 2.3 | Technical Landscape｜技术路线全景 |
| 2.4 | Technical Evolution｜技术演化 |
| 2.5 | Novel Perspective｜新增视角 |
| 3.1 | Literature Coverage｜文献覆盖 |
| 3.2 | Key Findings｜主要发现 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## Benchmark（评测基准型）

从待测能力出发，沿样本、执行环境、评分器走一遍。核对模型、提示和预算，区分能力差异与污染、饱和、评分器偏好。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Problem Definition｜问题定义 |
| 1.3 | Evaluation Gap｜评测缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Benchmark Design｜基准设计 |
| 2.3 | Task Structure｜任务结构 |
| 2.4 | Evaluation Protocol｜评测协议 |
| 2.5 | Innovation｜核心创新 |
| 3.1 | Experimental Setup｜实验设置 |
| 3.2 | Main Results｜主要实验结果 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## Dataset（数据集型）

说明目标群体、采样来源、标注单元、过滤与划分步骤。用覆盖率、一致性或下游验证衡量价值，检查代表性和泄漏风险。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Scope & Definition｜数据范围与定义 |
| 1.3 | Data Gap｜数据缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Data Collection｜数据采集 |
| 2.3 | Dataset Structure｜数据结构 |
| 2.4 | Annotation & Quality Control｜标注与质检 |
| 2.5 | Dataset Contribution｜数据集贡献 |
| 3.1 | Validation Setup｜验证设置 |
| 3.2 | Data Quality & Utility｜数据质量与效用 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## System（系统与平台型）

适用于系统、工具和平台。沿一次请求说明接口、数据流、调度和容错。在明确的硬件、并发、负载条件下比较延迟、吞吐和成本。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Problem Definition｜问题定义 |
| 1.3 | System Bottleneck｜系统瓶颈 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | System Design｜系统设计 |
| 2.3 | System Architecture｜系统架构 |
| 2.4 | Execution Workflow｜执行流程 |
| 2.5 | Engineering Innovation｜工程创新 |
| 3.1 | Deployment Setup｜部署设置 |
| 3.2 | System Performance｜系统性能 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## Theory（理论型）

交代假设、关键引理与主定理之间的依赖，再解释证明关键步。比较新旧界限或给出反例，区分形式证明与数值验证。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Problem Definition｜问题定义 |
| 1.3 | Theoretical Gap｜理论缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Assumptions & Approach｜假设与思路 |
| 2.3 | Theorem Structure｜定理结构 |
| 2.4 | Proof Strategy｜证明路径 |
| 2.5 | Theoretical Contribution｜理论贡献 |
| 3.1 | Conditions & Comparisons｜成立条件与比较对象 |
| 3.2 | Main Results｜主要理论结果 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## Empirical Study（实证研究型）

明确假设、变量、测量和识别策略，再给样本、处理、对照、效应量和稳健性。评估因果解释、混杂与外推限制。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Research Question｜研究问题 |
| 1.3 | Evidence Gap｜证据缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Study Design｜研究设计 |
| 2.3 | Variables & Controls｜变量与控制 |
| 2.4 | Analysis Procedure｜分析流程 |
| 2.5 | Novel Perspective｜新增视角 |
| 3.1 | Experimental Setup｜实验设置 |
| 3.2 | Key Findings｜主要发现 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |

## Position Paper（观点型）

区分前提、主张与推论，分别解释案例、引文、假设与作者验证能支持什么。检查反方观点与可证伪条件。

| 编号 | 二级标题 |
| --- | --- |
| 1.1 | Motivation｜研究动机 |
| 1.2 | Central Question｜核心问题 |
| 1.3 | Debate Gap｜争议与缺口 |
| 2.1 | Core Insight｜核心洞察 |
| 2.2 | Proposed Perspective｜主张与视角 |
| 2.3 | Argument Structure｜论证结构 |
| 2.4 | Reasoning Steps｜论证过程 |
| 2.5 | Conceptual Contribution｜概念贡献 |
| 3.1 | Evidence Base｜证据来源 |
| 3.2 | Supported Claims｜证据支持的结论 |
| 4.1 | Critical Thinking｜独立评价 |
| 4.2 | Research Inspiration｜科研启发 |
