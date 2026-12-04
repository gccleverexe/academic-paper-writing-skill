# Academic Paper Writing Skill (`academic-paper-writing`)

一个面向计算机 / 机器学习会议与期刊论文写作的 Agent Skill，沉淀自完整投稿与修改周期（审稿人视角批评、导师修改意见、LaTeX/LNCS 排版排障与双盲验收），涵盖从**叙事定稿、实验数据核查、行文去 AI 味、LaTeX/BibTeX 工程到双盲与版面量化验收**的五阶段工作流。

## 核心特点

- **渐进式加载（Progressive Disclosure）**：主文件 `SKILL.md` 凝练 6 条红线与 5 阶段主流程，4 份专题手册按任务按需读取，不浪费上下文。
- **去 AI 味定量化**：不靠空泛形容词，直接给出全文硬配额（`"X, not Y"` ≤ 3、`First/Second` 骨架 ≤ 1、自证限定词各 ≤ 1、图注机械化、降 claim 不加自白尾巴）。
- **叙事与证据对齐**：摘要五段式与 `≤35% / ≥40% / ≤200 词` 约束、摘要/引言/正文三层数字分工、Method/Results 严格边界、文本与磁盘产物零脱节。
- **LNCS / LaTeX 实战排障**：涵盖 `natbib`+`llncs` 参考文献强分页修复、`amssymb`/`newtxmath` 顺序、`\institutename` 安全匿名化、`splncs04` arXiv 规范、`pdftotext -bbox` 末页填充率与 `pdftoppm` 视觉门禁。
- **零依赖自动体检脚本**：`scripts/audit_paper.py`（纯 Python 3 标准库）一键扫描摘要字数与分句占比、AI 句式配额、悬空 `\ref`、`.bib` 冲突及 PDF 双盲泄露。

## 目录结构

```text
academic-paper-writing/
├── SKILL.md                                  # 主指令与五阶段工作流
├── references/
│   ├── prose-de-ai.md                        # 行文打磨、去 AI 味配额与改写对照
│   ├── narrative-and-structure.md            # 摘要/引言同构、科学问题与图文符号对齐
│   ├── experiment-data-discipline.md         # 数据完整性、协议同步与批量续跑防坑
│   └── latex-and-bib-engineering.md          # LNCS 排版排障、BibTeX 与双盲验收
└── scripts/
    └── audit_paper.py                        # 自动化静态与 PDF 体检脚本
```

## 安装方式

### Antigravity

- **全局安装**（所有项目生效）：将 `academic-paper-writing/` 目录复制到 `~/.gemini/config/skills/academic-paper-writing/`。
- **项目内安装**（随仓库共享）：复制到项目根目录的 `.agents/skills/academic-paper-writing/`。

### Claude Code / Cursor / 其他支持 Agent Skills 的工具

将 `academic-paper-writing/` 复制到对应工具的技能目录（如 `.claude/skills/academic-paper-writing/` 或 `~/.claude/skills/academic-paper-writing/`）。

## 体检脚本用法

```bash
python academic-paper-writing/scripts/audit_paper.py \
  --tex main.tex \
  --bib refs.bib \
  --pdf main.pdf \
  --max-abstract-words 200
```

- 仅传 `--tex` 可离线检查摘要字数、去 AI 味配额、悬空 `\ref` 及自动发现的 `.bib` 问题。
- 附加 `--pdf` 后，会额外执行二进制路径/WPS 元数据残留扫描；若系统已安装 `poppler`（`pdfinfo` / `pdftotext`），还会自动核查 PDF 元数据、正文自指词与末页填充率。
