---
name: academic-paper-writing
description: >-
  Academic paper writing, de-AI prose editing, narrative structuring, experiment-data
  integrity checking, LaTeX/LNCS typesetting, bibliography verification, and double-blind
  pre-submission auditing. Use whenever drafting, revising, polishing, compressing, or
  reviewing research papers (写作、润色、去AI味、改摘要引言、核查实验数据、LaTeX/LNCS排版、
  参考文献核实与双盲投稿前验收).
---

# Academic Paper Writing & Pre-Submission Runbook

本 Skill 将实证总结的学术论文写作、去 AI 味、数据纪律、LaTeX 排版与投稿验收经验组织为可执行的分阶段工作流。原则：**先定叙事与证据，再磨行文，最后做量化排版与双盲验收；凡可测量的问题先实测再动手。**

## 何时加载哪个参考文档（按需读取）

为节省上下文，按当前任务只读取对应参考模块：

- **写/改正文、润色、去 AI 味、降 claim** → [references/prose-de-ai.md](./references/prose-de-ai.md)
- **写/改题目、摘要、引言、方法/结果边界、图表对齐** → [references/narrative-and-structure.md](./references/narrative-and-structure.md)
- **核查实验数据、续跑脚本、协议一致性、负结果取舍** → [references/experiment-data-discipline.md](./references/experiment-data-discipline.md)
- **LaTeX/LNCS 排版、压页、参考文献、双盲检查** → [references/latex-and-bib-engineering.md](./references/latex-and-bib-engineering.md)
- **自动化静态/PDF 体检脚本** → [scripts/audit_paper.py](./scripts/audit_paper.py)

---

## 核心红线（任何阶段不可违反）

1. **去 AI 味第一原则**：AI 味的本质不是禁用词表，而是**把严谨均匀涂抹在每个句子上**。脆弱结论多写两句，常规描述干脆放手。
2. **全文修辞配额硬上限**：
   - `"X, not Y"` 防御性对仗：**≤ 3 处**（只留信息增量最大者）
   - `First / Second / Third` 枚举骨架：**≤ 1 处**（留给引言答 RQ）
   - 自证式限定词（`pre-specified`, `carefully`, `rigorously` 等）：**各 ≤ 1 处**（首次定义处）
   - `remains poorly understood` 类套话：**≤ 1 处**
3. **文本与数据零脱节**：论文描述的实验协议（划分、归一化、超参、样本数 `n`）必须与磁盘产物完全一致；禁止"文本先行于数据"的悬置债。
4. **负结果诚实下限**：摘要/结论中提及或暗示的任何负结果/反转结论，正文必须保留对应表格或定量证据，不得删除。
5. **参考文献零幻觉**：每条新增文献必须经官方页 / DBLP / Crossref 逐项核实作者全名、题名、venue、年份与页码。
6. **实测优先于直觉**：排版问题先用 `pdftotext -bbox` / `pdftoppm` 量化或渲染确认，不修目测幻觉。

---

## 标准五阶段工作流

### Phase 1: 叙事定稿（Title / Abstract / Introduction / Scope）
- **摘要结构**：`Background → Gap → Motivation → RQ → Findings`，满足"为什么研究" ≤ 35%、"发现了什么" ≥ 40%、总词数 ≤ 200（或目标会议上限），**用脚本精确数词**。
- **科学问题显性化**：立出带实践赌注的深层问题（回答"为什么值得做"而非"做了哪些实验"）；摘要末句正面回答题目问题。
- **动机词与实验对齐**：没做对应维度扫描就不写该动机词（如未扫数据量则不写 `data-scarce domains`）。
- **信息分层**：摘要给**定性结论** → 引言给**每问一句的定性预告** → 正文给**完整判据、百分比与阈值**。
- **章节边界**：Method 只写协议与公式，sanity check / 资格核查数字全部移入 Results；图上出现的公式与双检查点符号必须在正文显式定义并说明分工。
- 详见 [references/narrative-and-structure.md](./references/narrative-and-structure.md)。

### Phase 2: 实验数据与证据核查
- 交付或填入任何汇总数字前，先核验每格样本数 `n`（防残缺运行在 JSON/CSV 中自我暴露）。
- 核对论文协议描述与实际产出代码/结果的一致性；不一致则二选一立即闭环（重跑或改回如实口径）。
- 批量补跑或续跑实验前，检查分片负载均衡、后台启动方式与幂等 `done()` 产物校验。
- 详见 [references/experiment-data-discipline.md](./references/experiment-data-discipline.md)。

### Phase 3: 行文打磨与去 AI 味
- 拆掉 `;` + `:` + 并列的多层打包句；**冒号仅用于定义、列表、公式引导**。
- 消除三层以上括号嵌套和长从句叠加；括号限定语改为关系从句或独立短句。
- 图注只留机械信息（图类型、轴、线型/图例），限定语与方法说明移回正文。
- 清除口语化拟人归纳与术语失真（用量化移动量 + 点名被排除混杂 + "不足以解释"替代空泛断言；量级词匹配真实差异）。
- **降 claim 只降措辞强度，不加自白尾巴**；结论段不写不足，至多在作者明确同意后加一句 future direction。
- 运行 `python scripts/audit_paper.py --tex <main.tex>` 扫描全文配额与 AI 句式痕迹。
- 详见 [references/prose-de-ai.md](./references/prose-de-ai.md)。

### Phase 4: LaTeX 排版与参考文献工程
- 按目标模板（如 LNCS）排查常见宏包与分页陷阱（`natbib` 的 `\bibsection` 强分页、`amssymb` 先于 `newtxmath`、`\institutename` 匿名化、`\Description` 兼容占位、`microtype` 开启）。
- 调版面时**优先加/减连续文本，少增删浮动体表**；表格超长时优先同行合并（如成对设置合入一格）。
- 清理 `.bib`：arXiv 统一规范（`splncs04` 用 `note = {arXiv preprint arXiv:...}` 并删 `url`）、去除未引用条目、消除 `volume`+`number` 冲突、逐条核实新增文献。
- 删去任何环境/条目后立即全文检索悬空 `\ref{}`。
- 详见 [references/latex-and-bib-engineering.md](./references/latex-and-bib-engineering.md)。

### Phase 5: 编译、目检与双盲验收（每次交付必跑）
1. **全版本编译**：若同步维护多语言版本（如 EN/ZH），改一处即全部编译，直至 `Label(s) may have changed` 消失。
2. **三项硬验收指标**：
   - 页数严格达标（不爆页、无异常大块留白）
   - LaTeX 编译错误数 = 0
   - 未定义引用（`undefined citations`）与悬空交叉引用（`undefined references`）= 0
3. **量化与视觉复核**：
   - 用 `pdftotext -bbox` 测量末页填充率与对齐问题（先测再修）。
   - 凡涉及浮动体（图/表）改动，必须用 `pdftoppm` 渲染整篇页面目检版面，不可只看总页数。
4. **双盲三件套 + 脚本体检**：
   ```bash
   python scripts/audit_paper.py --tex main.tex --bib refs.bib --pdf main.pdf
   ```
   核查 PDF 元数据（含嵌入图片的 Creator/Author）、二进制路径残留与正文自指词。
