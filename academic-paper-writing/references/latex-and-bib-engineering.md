# LaTeX / LNCS 排版、参考文献与双盲验收指南

本指南汇编会议论文（尤其是 Springer LNCS / `llncs` + `splncs04`）的高频排版踩坑修复、参考文献治理与量化验收方法。

---

## 一、LNCS / LaTeX 高频排版陷阱与修复

### 1. `natbib` + `llncs` 参考文献被强制另起一页
- **症状**：结论尾多溢出两行 → 参考文献整体跳到下一页 → 留下近整页空白 → 爆页。`\raggedbottom` 对此无效。
- **根因**：`natbib` 与 `llncs` 组合下的默认 `\bibsection` 带强制分页副作用。
- **对照排查法**：临时把 `\bibliography{...}` 替换成 `\noindent TEST`，若 `TEST` 紧接结论未换页，即可确诊。
- **修复**：在导言区加入：
  ```latex
  \renewcommand{\bibsection}{\section*{References}}
  ```

### 2. 宏包冲突与加载顺序
- **`newtxmath` vs `amssymb`**（报错 `\Bbbk already defined`）：必须 **`\usepackage{amssymb}` 在前，`newtxtext`/`newtxmath` 在后**。
- **必加排版增强**：`\usepackage{microtype}`（显著减少断行溢出并自然节省行数）。
- **浮动体间距微调**：`llncs` 默认浮动间距 8mm 偏宽，压页时收紧到 **5–6mm**（`\setlength{\textfloatsep}{5.5mm plus 1mm minus 1mm}` 等）属于视觉安全区间。

### 3. LNCS 匿名化与版本兼容
- **严禁直接清空 `\institutename`**：`llncs` 内部由 `\institutename` 定义 `\fnnstart`，`\maketitle` 依赖该计数器，直接 `\renewcommand{\institutename}{}` 会触发 `Missing number` 报错。应重定义为"只做内部计数器记账、不输出机构文字"，或使用标准匿名占位字符串。
- **图的可访问性宏 `\Description`**：本机旧版 `llncs`（如 v2.26）可能未定义 `\Description`，在导言区添加占位：
  ```latex
  \providecommand{\Description}[1]{}
  ```
  本地编译顺利通过，投稿系统若用新版类文件则会正常生效。

### 4. 版面填充与表格压缩策略
- **加内容优先加连续文本，少加浮动体表**：文本可自然流式填满空白；新增浮动体表极易触发跨页级联重排，甚至把一小张表挤出半页空白。
- **表格瘦身**：将成对关联的配置合并进同一单元格（如 L3/L5 成对合写，8 行立减为 4 行），优先压缩行高而非牺牲可读字号。

---

## 二、参考文献治理（BibTeX / `splncs04`）

1. **arXiv 统一格式**：`splncs04` 样式不识别 `eprint` 字段。统一写作：
   ```bibtex
   note = {arXiv preprint arXiv:XXXX.XXXXX}
   ```
   并**删除 `url` 字段**，防止参考文献中印出难看的裸 URL。
2. **杜绝未引用孤儿条目**：`.bib` 中未被 `\cite{}` 的条目不会渲染；每增加一篇参考文献，必须在正文落定明确引用点（例如在 Related Work 按方法家族归类并逐一挂接）。
3. **新增文献逐条实证核查（零幻觉）**：每条新增文献必须检索官方页面 / DBLP / Crossref 核实：
   - 所有作者全名拼写与顺序
   - 论文标题
   - Venue 全称/规范缩写、年份、卷期与页码
   - 严禁凭记忆编写"看起来存在"的 BibTeX 条目。
4. **消除字段冲突警告**：`volume` 与 `number` 并存常触发 BibTeX 警告（如 AAAI 会议论文条目只保留 `volume` + `pages`，删除多余的 `number`）。
5. **时效性与页数预算权衡**：在 Related Work 用少量近两年（2025/2026）综述或范式转向文献体现前沿视野即可，不必机械追平旧文献数量；页数封顶时，每新增一条参考文献都意味着必须从正文等量腾出空间。

---

## 三、量化版面、双盲核查与交付验收

### 1. 实测优先，不修目测幻觉
- 遇到"参考文献似乎缩进了 2.5cm""页边距不齐"等目测质疑时，先测量坐标再决定是否修改：
  ```bash
  pdftotext -bbox -f N -l N main.pdf -
  ```
  比对正文与参考文献行首的 `xMin`（经常发现只是悬挂缩进造成的视觉错觉），证实为误报则不改。

### 2. 量化末页填充率
- 取末页 `pdftotext -bbox -f N -l N main.pdf -` 中所有文本块的最大 `yMax`，除以页面文本块底端坐标（LNCS 约 `700pt`），得到客观的末页填充率，用数据确认版面"顶满"而非凭感觉。

### 3. 删改交叉引用与多轮收敛
- 删除任何表/图/节/公式环境后，立刻全文检索悬空引用：
  ```bash
  grep -rnE "\\\\(ref|eqref|autoref)\{[^}]*已删标签" .
  ```
- 只要 `latexmk` / `pdflatex` 日志仍出现 `Label(s) may have changed` 或 `Rerun to get cross-references right`，必须继续编译直到归零。

### 4. 双盲匿名核查三件套 + 图片元数据
投稿前逐项执行，全部清零方可提交：
1. **PDF 元数据**：`pdfinfo main.pdf`（核查 `Author`、`Creator`、`Producer`、`Title` 无作者/机构名）。
2. **二进制路径残留**：`strings main.pdf | grep -iE "home|users|admin|git|desktop|dropbox"`（防止本地路径泄露）。
3. **正文自指词**：`pdftotext main.pdf - | grep -iE "github\.com|gitlab|repo|our previous|our prior|in our earlier|anonymous"`（核查自指与未匿名链接）。
4. **嵌入图片元数据**：检查所有导出图（PDF / PNG / EPS，尤其是 WPS / PowerPoint / Illustrator 导出图）的 `Creator`/`Author` 元数据（如 `pdfinfo fig1.pdf`），必要时剥离元数据重导出。

### 5. 每次交付的硬验收门禁
- **全版本同步编译**：若同步维护 EN / ZH 两版，每次修改后两版一并编译。
- **三项必报指标**：`页数`、`LaTeX Error = 0`、`Undefined citations/references = 0`。
- **浮动体改动必做视觉目检**：凡改动图/表/浮动参数，必须执行：
  ```bash
  pdftoppm -png -r 150 main.pdf page_preview
  ```
  逐页看图检查版面——总页数不变不代表没有出现半页或整页空白。
