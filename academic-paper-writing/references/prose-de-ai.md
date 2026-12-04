# 行文打磨与去 AI 味指南（Prose & De-AI Craft）

## 核心诊断：什么是真正的"AI 味"

AI 味的本质不是某几个"黑名单词"，而是**把严谨均匀地涂抹在每一个句子上**。
- **AI 倾向**：每句话都加防护栏、每条结论都附带反向声明、每个章节复用同一套枚举模板、图注里塞满方法论免责声明。
- **人类专家写法**：谨慎是有梯度的——真正脆弱或反直觉的结论多写两句限定与证据，常规事实和稳健观察干脆利落地陈述。

---

## 一、全文修辞配额表（硬上限）

修改整篇稿件时，先盘点以下四类高危结构的全文出现次数，超额即改：

| 结构 / 措辞 | 全文上限 | 保留位置 | 超额处理方式 |
| :--- | :--- | :--- | :--- |
| `"X, not Y"` 防御性对仗 | **≤ 2–3 处** | 信息增量最大的核心概念辨析（如"操作性窗口而非普适最优"） | 删掉否定半句，或拆成独立陈述句。每条结论都包自我否定会让审稿人起疑。 |
| `First / Second / Third` 枚举骨架 | **≤ 1 处** | 引言中集中回答研究问题 / 贡献处 | 其余章节改为自然段逻辑过渡，避免连续多节出现 `"Two boundaries matter. First... Second..."`。 |
| 自证式限定词（`pre-specified`, `carefully`, `rigorously`, `systematically`） | **各 ≤ 1 处** | 首次定义协议/标准处 | 后文全部删除。反复自证清白是 `"be careful and honest"` 指令下的典型生成痕迹。 |
| 教科书开场与套话（`"X underpins applications such as..."`, `"remains poorly understood"`） | 开场 **0 处**；套话 **≤ 1 处** | 套话最多留引言缺口处 1 次 | 开场直接抛具体问题或矛盾现象，不铺背景百科。 |

---

## 二、句法与标点纪律

### 1. 冒号使用红线
- **允许**：定义、列表引导、公式引导。
- **禁止**：句中解释性粘连，尤其禁止 `分号 + 冒号 + 并列` 的信息打包长句。
- **反例**：`"The criterion is worst-case; the bulk degrades less: across the 24 cells..."`
- **改法**：拆成两到三个短句，每句只承载一个命题。

### 2. 括号与从句嵌套上限
- **三层括号/多层从句叠加 = 业余与机器感**。典型事故形态：结论段连续六句都是限定句，或单句同时叠加 `冒号 + 两层括号 + whereas + which + suggesting`。
- **操作准则**：
  - 单句最多 1 处括号，且仅放简短补充（符号、缩写、样本数）。
  - 凡括号内包含独立判断或转折，拆成关系从句或下一句。
  - 避免连续两句以上以 `whereas` / `although` / `while` 开头的让步套娃。

### 3. 图注与表注极简主义
- **只写机械信息**：这是什么图/表、横纵轴是什么、各曲线/颜色/阴影代表什么、误差条含义（如 mean ± std）。
- **禁止**：在图注里重复完整实验协议或塞入长段方法论免责声明（这是怕读者漏掉限定的典型 AI 倾向）。解释性限定全部移回正文。

---

## 三、逻辑精度与术语校准

### 1. 清除口语化拟人归纳与过度推断
| 反例（AI / 口语化毛病） | 诊断 | 规范改写模板 |
| :--- | :--- | :--- |
| `"Both controls point the same way."` | 拟人化；对照实验不会"指方向"。 | 给出具体移动方向与量化幅度。 |
| `"This is a property of the architectures rather than a by-product of how the arms were built."` | 排除两个混杂因素推不出"本质属性"（假二分法）。 | **量化移动量 + 点名被排除的混杂 + 仅断言"不足以解释"**（如 `"Controlling for A and B shifts the gap by at most X, which is insufficient to account for the observed Y."`）。 |

### 2. 术语与量级严格匹配
- **术语失真比口语更致命**：例如仅 0.03 个百分点的变动绝不可写 `"the order of magnitude survives"`——这是用大词包装微末差异。
- 核对高频易混词：
  - **percentage points (pp)** vs. **relative %**（绝对百分点变化 vs 相对变化）
  - **statistically significant** vs. **practically substantial**
  - **order of magnitude**（严格指约 10 倍量级）
  - **consistent / monotonic / robust**（仅在跨越所有受测维度均成立时使用）

---

## 四、降 Claim 与结论段原则

1. **降 claim 只降措辞强度，不加边界句/自白尾巴**：
   - 错误做法：保留强断言，再在句尾挂半句 `"..., although this may not generalize to all settings and requires careful interpretation."`
   - 正确做法：直接把动词或范围词降档（如 `proves` → `indicates`、`universally` → `across the tested regimes`），句子干净收尾。
2. **结论段不自曝短板**：
   - 除非目标会议/期刊强制要求独立的 `Limitations` 小节，否则 **Conclusion 不列不足/缺陷**。
   - 结论末至多保留一句简洁的 future direction，且须经作者明确同意后再写。
