# -*- coding: utf-8 -*-
"""生成 Python 课程设计学习报告（docx）。

用法：python build_report.py
输出：report/学号_姓名_Python课程设计学习报告.docx
"""

from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent
OUT_DIR = ROOT
OUT_DIR.mkdir(exist_ok=True)

BODY_FONT = "宋体"
HEAD_FONT = "黑体"
MONO_FONT = "Consolas"

doc = Document()

# ---------- 页面与默认样式 ----------
section = doc.sections[0]
section.page_width = Cm(21)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.4)
section.bottom_margin = Cm(2.2)
section.left_margin = Cm(2.6)
section.right_margin = Cm(2.6)

normal = doc.styles["Normal"]
normal.font.name = BODY_FONT
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)
normal.paragraph_format.line_spacing = 1.5
normal.paragraph_format.space_after = Pt(6)


def set_run_font(run, name, size=None, bold=None, color=None):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color


def heading(text, level=1):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.space_before = Pt(14 if level == 1 else 10)
    paragraph.paragraph_format.space_after = Pt(6)
    paragraph.paragraph_format.keep_with_next = True
    run = paragraph.add_run(text)
    set_run_font(run, HEAD_FONT, 16 if level == 1 else 13.5, True)
    return paragraph


def add_rich_text(paragraph, text, size):
    """把 `代码` 反引号片段渲染为等宽字体，其余为正文宋体。"""
    for index, part in enumerate(text.split("`")):
        if not part:
            continue
        run = paragraph.add_run(part)
        if index % 2 == 1:
            set_run_font(run, MONO_FONT, size - 1)
        else:
            set_run_font(run, BODY_FONT, size)


def strip_ticks(text):
    return text.replace("`", "")


def body(text, indent=True, size=12, bold_prefix=None):
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.first_line_indent = Pt(24) if indent else Pt(0)
    if bold_prefix:
        run = paragraph.add_run(bold_prefix)
        set_run_font(run, HEAD_FONT, size, True)
    add_rich_text(paragraph, text, size)
    return paragraph


def bullet(text, size=12):
    paragraph = doc.add_paragraph(style="List Bullet")
    paragraph.paragraph_format.line_spacing = 1.5
    paragraph.paragraph_format.space_after = Pt(3)
    add_rich_text(paragraph, text, size)
    return paragraph


def shade(paragraph, fill="F2F2F2"):
    p_pr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    p_pr.append(shd)


def code_block(text):
    for line in text.rstrip("\n").split("\n"):
        paragraph = doc.add_paragraph()
        paragraph.paragraph_format.left_indent = Pt(18)
        paragraph.paragraph_format.space_after = Pt(0)
        paragraph.paragraph_format.line_spacing = 1.15
        shade(paragraph)
        run = paragraph.add_run(line if line else " ")
        set_run_font(run, MONO_FONT, 9)


def caption(text):
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.paragraph_format.space_before = Pt(2)
    paragraph.paragraph_format.space_after = Pt(10)
    run = paragraph.add_run(text)
    set_run_font(run, BODY_FONT, 9)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)


def table(headers, rows, widths=None):
    result = doc.add_table(rows=1, cols=len(headers))
    result.style = "Table Grid"
    result.alignment = WD_TABLE_ALIGNMENT.CENTER
    header_cells = result.rows[0].cells
    for index, text in enumerate(headers):
        header_cells[index].text = ""
        paragraph = header_cells[index].paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(text)
        set_run_font(run, HEAD_FONT, 10.5, True)
        shade(paragraph, "E8E2D0")
    for row in rows:
        cells = result.add_row().cells
        for index, text in enumerate(row):
            cells[index].text = ""
            paragraph = cells[index].paragraphs[0]
            paragraph.paragraph_format.line_spacing = 1.25
            run = paragraph.add_run(strip_ticks(text))
            set_run_font(run, BODY_FONT, 10.5)
    if widths:
        for row in result.rows:
            for index, width in enumerate(widths):
                row.cells[index].width = Cm(width)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return result


def image(path, width_cm, cap=None):
    path = PROJECT_ROOT / path
    if not path.exists():
        return False
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    paragraph.add_run().add_picture(str(path), width=Cm(width_cm))
    if cap:
        caption(cap)
    return True


# ---------- 封面 ----------
cover_gap = doc.add_paragraph()
cover_gap.paragraph_format.space_after = Pt(96)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run("Python 课程设计学习报告")
set_run_font(run, HEAD_FONT, 24, True)

subtitle = doc.add_paragraph()
subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = subtitle.add_run("——从指定任务到自主项目：Python 知识、技能与编程思维的整合与升级")
set_run_font(run, HEAD_FONT, 13, False)

doc.add_paragraph().paragraph_format.space_after = Pt(120)

info_rows = [
    ("学　　号", "____________________"),
    ("姓　　名", "____________________"),
    ("专业班级", "____________________"),
    ("指导教师", "____________________"),
    ("项目名称", "BlockLedger（我的像素账本）"),
    ("完成时间", "2026 年 11 月"),
]
info_table = doc.add_table(rows=0, cols=2)
info_table.alignment = WD_TABLE_ALIGNMENT.CENTER
for key, value in info_rows:
    cells = info_table.add_row().cells
    cells[0].text = ""
    cells[1].text = ""
    paragraph_key = cells[0].paragraphs[0]
    paragraph_key.paragraph_format.line_spacing = 1.2
    paragraph_key.paragraph_format.space_after = Pt(2)
    run_key = paragraph_key.add_run(key)
    set_run_font(run_key, HEAD_FONT, 11.5, True)
    paragraph_value = cells[1].paragraphs[0]
    paragraph_value.paragraph_format.line_spacing = 1.2
    paragraph_value.paragraph_format.space_after = Pt(2)
    run_value = paragraph_value.add_run(value)
    set_run_font(run_value, BODY_FONT, 11.5)
    cells[0].width = Cm(4.0)
    cells[1].width = Cm(8.5)

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ---------- 目录（页码由第一遍 PDF 提取后回填） ----------
heading("目　录", 1)
toc_items = [
    "一、课程总体学习回顾",
    "二、最后一次团队自选项目说明",
    "三、AI 编程工具辅助学习与实践",
    "四、学习成果的未来应用",
    "五、反思与改进",
    "六、结语",
    "附录 A　项目结构与技术栈",
    "附录 B　接口与数据表清单",
    "附录 C　测试清单与统计",
    "附录 D　参考资料与 AI 使用说明",
]

import json

from docx.enum.text import WD_TAB_ALIGNMENT, WD_TAB_LEADER

TOC_PAGES_FILE = ROOT / "toc_pages.json"
PAGES = {}
if TOC_PAGES_FILE.exists():
    PAGES = json.loads(TOC_PAGES_FILE.read_text(encoding="utf-8"))

for item in toc_items:
    paragraph = doc.add_paragraph()
    paragraph.paragraph_format.left_indent = Pt(18)
    paragraph.paragraph_format.space_after = Pt(2)
    paragraph.paragraph_format.tab_stops.add_tab_stop(
        Cm(15.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
    )
    run = paragraph.add_run(item)
    set_run_font(run, BODY_FONT, 12)
    page = PAGES.get(item.replace("　", " "))
    if page:
        run_page = paragraph.add_run("\t" + str(page))
        set_run_font(run_page, BODY_FONT, 12)

doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

# ---------- 一、课程总体学习回顾 ----------
heading("一、课程总体学习回顾")

body(
    "这门课的前几次任务都是教师指定的编程任务，从最基础的语法练习开始，逐步过渡到数据处理、文件读写、"
    "面向对象和第三方库的使用。回头看，这些指定任务看起来零散，但它们其实把 Python 程序设计最核心的几块能力"
    "都过了一遍：语法与数据类型、流程控制、函数与模块、容器类型、文件与异常、类与对象、库的调用方式，以及最容易被"
    "忽视的调试方法和代码规范。最后一次自选项目（BlockLedger 记账应用）之所以能推进下去，正是因为前面这些任务"
    "已经把“零件”都练过一遍，最后只是把它们组织成一个能跑起来的小型软件。下面我按能力线梳理自己在课程中的学习轨迹，"
    "并说明每一项能力是在哪一类任务里形成的。"
)

heading("1.1 基础语法、数据类型与流程控制：写“对”的第一步", 2)
body(
    "课程初期的任务集中在基础语法上：变量与类型、条件分支、循环、列表与字典的增删改查。这些内容单看很简单，"
    "但真正写起来，第一个坎是“把问题翻译成循环和判断”。我印象最深的是用字典做统计类练习：先把数据读成一个列表，"
    "再用字典按类别累加，最后按值排序输出。这个过程让我第一次体会到“数据结构选对了，代码就短一半”——如果坚持用两个"
    "平行列表存键和值，代码会变长且容易错位；换成字典之后，查找和累加都是一行。后来在 BlockLedger 里做“按月汇总账目”"
    "时，我几乎复用了同一套思路：用字典按月份聚合，键是 `YYYY-MM`，值是收入与支出的累加器。"
)
body(
    "流程控制方面，指定任务里的“分段计算”“按条件筛选”训练了我对边界条件的敏感度。比如判断一个分数区间，"
    "如果条件写成 `if score > 60 ... elif score > 70`，顺序错了逻辑就错；老师要求我们先画判断表再写代码，"
    "这个习惯后来直接用在成就系统的解锁判定上：先用表格列出每个成就的指标、阈值、依赖关系，再写条件，"
    "避免出现“阈值写反”这类低级错误。"
)

heading("1.2 函数、模块与代码组织：从“能跑”到“能看懂”", 2)
body(
    "函数与模块这部分，是课程里第一次让我意识到“代码是写给人看的”。指定任务要求把一段较长的脚本拆成若干函数，"
    "并且每个函数只做一件事。我当时的做法是把输入、计算、输出分成三层：`read_data()`、`compute()`、`print_result()`。"
    "拆分之后，调试时可以直接对中间结果打印检查，而不必在几百行里找问题。这个习惯在项目中变成了后端的服务层拆分："
    "`app/api` 只负责接收参数和返回响应，`app/services` 负责业务计算（例如月份边界、金额格式化），`app/models` 只描述表结构。"
    "模块化带来的另一个好处是“可测试”：函数输入输出明确，就能直接写断言。"
)
body(
    "课程里还强调了 `if __name__ == \"__main__\"` 的写法、相对导入、包的组织方式。这些看起来是工程细节，"
    "但在项目里非常关键——后端用 `app/` 包组织代码，前端用 `@/` 别名引用模块，都是同一套思路的延伸。"
)

heading("1.3 容器、文件读写与异常处理：处理“不干净”的数据", 2)
body(
    "文件读写和异常处理是课程中段的内容。指定任务要求读取文本或 CSV 文件，统计后写出结果。真正动手时才发现，"
    "最难的不是统计，而是“数据不干净”：空行、缺列、编码不对、数字里带逗号。我一开始用 `open()` 直接读，"
    "遇到编码错误程序就崩；后来学会了 `encoding=\"utf-8\"`、`try/except` 包裹、以及对每一行做 `strip()` 和字段校验。"
    "这段训练后来在做“往期账单”接口时派上了用场：数据库里的时间字段是 UTC，用户时区是 `Asia/Shanghai`，"
    "跨年边界（例如本地 1 月 1 日 00:30）如果直接按 UTC 分组就会算错月份，必须先用 `zoneinfo` 转成本地时间再归组。"
    "如果没有前面处理脏数据的经验，我大概会写出一个“大多数情况对、偶尔错一个月”的接口。"
)

heading("1.4 面向对象与第三方库：把“数据”和“行为”放在一起", 2)
body(
    "面向对象的部分，课程要求用类封装一个实体，并实现若干方法。当时我做的练习是“图书/学生”这类模型，"
    "体会是：类不只是把函数塞进一个 `class` 里，而是把“状态”和“操作状态的方法”绑定在一起。项目里后端用 SQLAlchemy"
    "的声明式模型描述表：`Transaction` 有 `kind`、`amount`、`occurred_at`，`SavingsEntry` 有存入/取出类型；"
    "金额字段用 `DECIMAL(15,2)` 存储、Python 侧用 `Decimal` 计算、接口层输出两位小数字符串。这三层一致性，"
    "就是“类型约束”思想的延伸——如果贪方便用 `float`，迟早会遇到 0.1+0.2 这类精度问题。"
)
body(
    "第三方库方面，课程里接触了 `requests`、`pandas` 一类的库，学会了“先读官方文档、再看示例、最后写最小可运行片段”"
    "的学习路径。项目里前端用到 ECharts 画统计图，我一开始直接全量引入，打包体积一下涨到 700 多 KB；"
    "后来查到可以按需注册组件并配合路由级动态导入，首屏包回到 180KB 左右。这个优化过程，本质上是把课程里“读文档找 API”"
    "的能力用在了工程问题上。"
)

heading("1.5 调试、测试与工程习惯：从 print 到自动化", 2)
body(
    "课程前期调试靠 `print`，中期开始用断点和日志，后期老师要求写单元测试。我的测试意识是被“返工”逼出来的："
    "有一次改了一个函数，另一个地方的输出悄悄变了，靠肉眼根本发现不了。写了断言之后，改动前先跑一遍测试，"
    "心里就有底。项目里我把这个习惯放大了：后端用 `pytest` 写接口测试（30 项），前端用 `Vitest` 写纯函数与组件测试"
    "（31 项），再加 2 条 `Playwright` 冒烟用例覆盖路由与键盘导航。测试不是为了“交作业”，而是为了在 AI 频繁改代码时"
    "能快速知道有没有改坏东西——这一点在多人协作、多工具并行的项目里尤其重要。"
)
body(
    "工程习惯方面，课程要求提交代码并写简单说明，这让我养成了“写文档”的习惯。项目中我们维护了 `docs/` 下的接口契约、"
    "UI 规范、测试计划、验收记录，以及一份 `AGENTS.md` 约束 AI 的行为边界。现在回头看，这些文档不是额外负担，"
    "而是团队协作和 AI 协作的“共同语言”。"
)

heading("1.6 思维变化：从“完成一个任务”到“组织一个小型软件”", 2)
body(
    "指定任务的特点是“边界清楚、验收标准单一”：输入什么、输出什么、用什么知识点，老师都写好了。自选项目完全不同——"
    "没有人告诉你应该有几个页面、数据表怎么设计、接口怎么划分。我的思维变化主要体现在三点：第一，先定“数据模型”再写代码，"
    "因为记账应用的核心是账目、分类、预算、储蓄这几张表之间的关系；第二，先定“接口契约”再做页面，前后端才能并行；"
    "第三，先定“验收标准”（哪几个视口、哪些交互、哪些边界数据）再让 AI 动手，否则会陷入“改一版、看一眼、再改一版”的循环。"
    "这三点，是从“做作业”到“做项目”最实质的升级。"
)

# ---------- 二、最后一次团队自选项目说明 ----------
heading("二、最后一次团队自选项目说明")

heading("2.1 项目基本信息", 2)
info_rows_2 = [
    ("项目名称", "BlockLedger（我的像素账本）——Minecraft 原版像素风的个人记账 Web 应用"),
    ("团队规模", "4 人团队"),
    ("本人角色", "核心开发 + 测试：负责后端统计/成就/储蓄/往期账单等接口与前端主要页面实现，以及自动化测试与人工验收"),
    ("项目主要功能", "账号与分类管理、本月账目增删改查、月预算、月汇总、往期账单书架、存钱罐存取与储蓄目标、年度/月度统计图表、19 项成就、设置页"),
    ("主要技术", "Python 3 + FastAPI + SQLAlchemy + MySQL 8.4 + Alembic + pytest；前端 Vue 3 + TypeScript + Vite + Pinia + Vue Router + ECharts（HTML/CSS 实现书页与像素控件）；Vitest + Playwright"),
    ("运行方式", "前后端分离：后端 `uvicorn app.main:app --port 8000`，前端 `npm run dev`（Vite 代理 `/api` 到后端）；数据库用本地 MySQL 8.4，执行 `alembic upgrade head` 建表"),
    ("代码仓库", "https://github.com/70ll/blockledger（公开仓库，main 分支）"),
]
table(["项目", "内容"], info_rows_2, widths=[3.2, 12.2])

heading("2.2 选题动因：为什么做记账应用", 2)
body(
    "选题有两个原因。第一是“有用”：我自己一直有记账习惯，但市面上的记账 App 要么信息过载，要么需要注册上传数据，"
    "我想要一个本地部署、数据在自己数据库里的极简版本。第二是“想练”：课程里学到的数据库、接口、前端、测试，"
    "正好可以在这类“增删改查 + 统计聚合”的应用里全部用一遍——记账应用的数据量不大，但几乎覆盖了典型业务系统的所有环节："
    "用户认证、主数据（分类）、业务流水（账目）、预算、统计、迁移和测试。"
)
body(
    "另外，我们选择了 Minecraft 像素风作为视觉方向。原因也很现实：如果做成普通 Web 后台，页面会非常像课程作业；"
    "而像素风 + 打开的实体书本这个交互母体，能逼着我们把“布局、字体、图标、边框、坐标”这些细节做到位，"
    "这部分恰好是我觉得最难、也最能体现“从能跑到好看”的地方。"
)

heading("2.3 项目整体结构与本人负责模块的关系", 2)
body(
    "项目是前后端分离结构：后端负责认证、账目、预算、汇总、统计、成就和储蓄；前端是单页应用，六个主页面共用一本书的"
    "外壳（`BookLayout`），每个页面填充左右两页的内容。整体目录如下（摘自项目 README）："
)
code_block(
    """blockledger/
├── frontend/                  # Vue 3 + TS + Vite
│   ├── src/
│   │   ├── assets/minecraft/  # 运行时像素素材（含 SOURCE.md 来源登记）
│   │   ├── components/        # BookLayout、Sidebar、SavingsJar、AchievementToast…
│   │   ├── views/             # 六个主页面：本月记账/往期账单/存钱罐/统计与图表/成就/设置
│   │   ├── features/          # 纯函数：统计桶、成就推导、书架分格、金额格式
│   │   ├── services/          # API 封装（fetch + 类型）
│   │   ├── stores/            # Pinia：auth / settings / achievements
│   │   └── router/
│   └── tools/                 # capture-ui.mjs（Playwright 截图与种子数据）
├── backend/                   # FastAPI + SQLAlchemy + MySQL
│   ├── app/{api,models,schemas,services,db,core}/
│   ├── alembic/versions/      # 0001~0004 迁移
│   └── tests/                 # pytest 接口与迁移测试
├── docs/                      # 需求、UI、接口契约、测试计划、各页验收记录
└── AGENTS.md                  # 项目约束与协作规则"""
)
body(
    "我负责的模块集中在三块：后端接口（统计、成就、储蓄、往期账单月份汇总）、前端主要页面（往期账单书架、统计图表、"
    "存钱罐、成就、设置），以及测试（pytest 接口测试、Vitest 纯函数测试、Playwright 冒烟测试和人工验收）。"
    "这三块和团队其他模块的关系是：认证、账目 CRUD、预算和汇总由队友完成，我在此基础上做“读”和“聚合”的接口；"
    "前端外壳与素材由队友提供，我在外壳里实现页面；测试则横跨前后端，负责把大家的改动“兜住”。"
)

heading("2.4 我具体完成的功能与代码", 2)
body(
    "（1）统计接口 `GET /api/v1/statistics?period=YYYY|YYYY-MM`。需求是“年度视图看 12 个月，月度视图看当月每一天”，"
    "同时要按用户时区归组、返回分类占比。实现上我先用 `parse_period` 解析参数并校验，再用 `ZoneInfo` 把本地月/年边界"
    "换算成 UTC 去查数据库，最后在 Python 里按 `bucket_key` 聚合。分类合计用 `(kind, name)` 做键累加，按金额降序返回。"
    "这个接口的难点不是 SQL，而是边界：本地时间和 UTC 差 8 小时，跨年时如果直接按 UTC 分组，1 月 1 日凌晨的账目会被算到上一年。"
    "我为此专门写了测试用例，用 `2026-12-31T23:30:00+08:00` 和 `2027-01-01T00:30:00+08:00` 两条记录验证分组结果。"
)
code_block(
    """# backend/app/api/statistics.py（节选）
def parse_period(period: str) -> tuple[str, date, date]:
    \"\"\"把 YYYY 或 YYYY-MM 解析成年度/月度区间，非法格式直接 422。\"\"\"
    if len(period) == MONTH_PATTERN_LEN:
        validate_month(period)
        year, month = map(int, period.split("-"))
        return "month", date(year, month, 1), date(year, month, monthrange(year, month)[1])
    validate_month(f"{period}-01")
    year = int(period)
    return "year", date(year, 1, 1), date(year, 12, 31)"""
)
body(
    "（2）成就统计接口 `GET /api/v1/achievements/stats`。成就页需要 19 项成就的进度，全部由真实数据推导：累计记账笔数、"
    "当前/最长连续记账天数、有记录的月份数、有预算的月份数、预算连续未超支月数、收支平衡月数、储蓄余额、"
    "是否完成储蓄目标。我在后端做了 `streak_lengths`（把日期去重排序后找连续段）和 `consecutive_month_streak`"
    "（把月份换算成“年×12+月”的整数再判断相邻）两个纯函数，前端只负责把指标映射到成就阈值。这样做的原因是："
    "“连续”这种逻辑最容易写错，放在后端可以用 pytest 直接测，前端不必重复实现一遍。"
)
body(
    "（3）储蓄接口与迁移。存入/取出属于“内部资金划转”，不能计入普通收入支出，所以我单独建了 `savings_entries`"
    "（kind 只有 deposit/withdraw、amount > 0 的检查约束）和 `savings_goals`（每用户一条目标），并写了 Alembic 迁移"
    "`0004_savings`。接口层 `POST /savings/deposits`、`POST /savings/withdrawals`、`PUT /savings/goal` 统一返回汇总对象，"
    "前端拿到就能刷新页面。取出金额超过余额时返回 422 并且不写库——这个规则我用测试固定住，避免以后改代码时把校验弄丢。"
)
body(
    "（4）往期账单接口 `GET /api/v1/months`。它按用户时区把账目归到自然月，返回每个月的笔数、收入、支出、结余，"
    "并按时间倒序。前端书架用这个列表生成“书”：每本书是一个月，书脊颜色由“年×12+月”确定性映射，相邻月份不撞色。"
    "点击书本再调用 `GET /transactions?month=` 打开该月详情。这样“书架”和“账本”就通过真实数据连起来了。"
)
body(
    "（5）前端页面。往期账单页是我从零写的：三列书架格，每格三个书格、三本书填满，右侧是复古滚动条（上/下按钮 + 轨道 + 滑块），"
    "书本用 CSS 画像素风书脊（整数像素硬条纹 + 左右明暗 + 右侧书页侧面），年份与月份用原版数字字形。"
    "统计页用 ECharts 做四区布局（总览、分类占比饼图、月度收支柱图、结余趋势），并改成路由级动态导入，把图表库从首屏包拆出去。"
    "存钱罐页用四层玻璃罐素材（底座 / 后玻璃 / 蒙版裁切的绿宝石层 / 前玻璃），绿宝石数量按“余额 ÷ 目标”铺 1–14 颗，"
    "只表达视觉密度、不代替金额；金额始终来自服务端。成就页做了一棵可连线的成就树、悬停提示和右上角达成提示条。"
    "设置页把界面缩放、亮度、动画开关等写入本地存储。"
)
image("docs/visual-evidence/statistics-year-1672.png", 14.2, "图 2-1　统计与图表页：年度总览、分类占比、月度收支与结余趋势（真实数据）")
image("docs/visual-evidence/savings-1672.png", 14.2, "图 2-2　存钱罐页：玻璃罐分层素材、储蓄目标进度与最近存取记录")
image("docs/visual-evidence/achievements-hover.png", 14.2, "图 2-3　成就页：成就树、悬停进度提示与「已解锁 N / 19」计数")
body(
    "（6）页面统一。做到后面几页时我发现一个共性问题：每个页面的标题位置、字号、字重都不一样，看起来像“拼起来的”。"
    "我后来把标题规格抽成统一坐标：图标 54×54、标题 39px、行高 1、底部 3px 棕色分隔线，页面内边距调到 47/69px，"
    "让「往期账单」「存钱罐」「成就」的标题和「本月记账」完全对齐（1672×941 实测图标在 x=487/y=259、标题在 x=551/y=267）。"
    "还发现全局 `font-synthesis: none` 会让黑体 900 字重“看起来不粗”，需要在页面根节点重新打开 `font-synthesis: weight`，"
    "中文才会真正加粗。这类“看起来差不多、其实差一点”的细节，是最花时间的部分。"
)

heading("2.5 我负责的内容如何综合运用前几次任务的知识", 2)
table(
    ["前几次指定任务的能力", "在 BlockLedger 中的具体运用"],
    [
        ("列表、字典、循环与条件", "按月/按日分桶聚合、成就进度映射、书架分格与补空位"),
        ("函数与模块拆分", "`statistics.py`、`achievements.py`、`savings.py`、`history.py` 各自单一职责；纯函数抽到 `features/`"),
        ("文件读写与异常处理", "Alembic 迁移脚本、种子数据与截图工具、接口参数校验失败返回 422"),
        ("面向对象与类", "SQLAlchemy 模型（User/Category/Transaction/MonthlyBudget/SavingsEntry/SavingsGoal）"),
        ("第三方库与文档阅读", "FastAPI、SQLAlchemy、ECharts、Playwright、python-docx 的按需使用"),
        ("调试与测试意识", "pytest 30 项、Vitest 31 项、Playwright 2 项，以及浏览器冒烟脚本"),
        ("数据库与 SQL", "7 张表、外键与唯一约束、索引、4 个迁移版本、DECIMAL 金额与 Decimal 计算"),
        ("工程习惯（文档/Git）", "`docs/` 下的接口契约、验收记录、`AGENTS.md` 约束、按任务拆分提交"),
    ],
    widths=[5.6, 9.8],
)

heading("2.6 相比指定任务的“升级”", 2)
body(
    "第一次升级是“规模”：指定任务通常是一个脚本、几十行；项目是 19 个接口、7 张表、6 个页面、15 个测试文件"
    "（后端 7 + 前端 8），"
    "代码分布在前后端两个技术栈里。第二次升级是“协作”：指定任务只对自己负责，项目要处理接口契约、页面复用、"
    "素材统一和冲突合并。第三次升级是“验证方式”：以前是“运行一次看输出对不对”，现在是“自动化测试 + 多视口截图 + "
    "人工边界数据验收”。第四次升级是“AI 使用方式”：以前是遇到报错问一句，现在是给 AI 设计约束（技术栈、目录、设计规范、"
    "验收标准），让它按流程产出，再由我审查。"
)
body(
    "我认为最能说明“升级”的，是“字体与坐标统一”这件事。指定任务里从来没有“坐标”问题——输出到控制台就行；"
    "但项目里，标题差 3px、字号差 1px，用户一眼就能看出“不齐”。为了解决它，我们把“设计令牌”写进文档，"
    "用截图工具量 DOM 矩形，逐页核对数值，再让 AI 按数值改样式。这种“用数据约束视觉”的方法，是课程里学不到的，"
    "但它其实来自课程里最基础的习惯：先测量，再改动。"
)

heading("2.7 团队协作与最大困难", 2)
body(
    "团队 4 人分工协作，我负责的是代码实现与测试两块，具体交付内容如下表。"
)
table(
    ["我负责的部分", "具体内容"],
    [
        ("后端接口与数据", "统计接口（年度/月度分桶）、成就统计接口、储蓄汇总与存取接口、往期账单月份汇总接口；对应表结构与 Alembic 迁移、接口参数校验与错误码"),
        ("前端页面", "往期账单书架、统计与图表、存钱罐、成就、设置五个页面；页面标题坐标与字重的统一、像素风样式与图表配置"),
        ("测试与验收", "pytest 接口测试、Vitest 纯函数与组件测试、Playwright 冒烟用例；四视口截图对比与边界数据的人工验收"),
    ],
    widths=[3.6, 12.4],
)
body(
    "沟通方式主要是“文档 + 任务板”：需求写在 `docs/`，接口写在 `api-contract.md`，每个人改代码前先看契约；"
    "冲突主要出现在共享文件上，比如 `style.css` 和 `LedgerView.vue` 被多人同时修改，曾经出现过一次样式文件被错误替换、"
    "导致大量中文变成乱码的事故，最后是通过“重新从构建产物恢复 + 逐条修复”救回来的。这件事之后我们定了规则："
    "共享文件不整体重写，只做局部替换；改之前先读最新内容；改完立刻跑构建和测试。"
)
body(
    "我个人遇到的最大困难是“AI 生成的效果和预期出入大”。项目一开始把参考图交给 AI 生成页面，出来的东西结构对了、"
    "但细节很粗糙：边框太细、字体偏小、坐标不统一、图标尺寸不对、书本会超出书页范围。前几轮我一直在“描述—生成—不满意—"
    "再描述”的循环里打转，效率很低。后来我换了方法：第一，把“视觉规格”量化成可核对的数值（例如“面板边框 4px、"
    "标题 39px、图标 54px、标题坐标 x=551/y=267”）；第二，用 Playwright 截图工具在 1672/1366/1920/420 四个视口"
    "自动截图，并量取 DOM 矩形，把“感觉不对”变成“数值不对”；第三，让 Codex 与 DeepSeek Harness 分工——一个负责"
    "实现与自测，一个负责审查与补充，改完互相看 diff；第四，用 GPT 把口语化的需求改写成结构化提示词（包含背景、约束、"
    "验收标准、禁止事项）。这套流程把“改到满意”从十几轮压到了两三轮。"
)
body(
    "另一个困难是“素材标准”。比如箱子图标，我们前后试了几版都和不预期不符：要么透视不对，要么金属锁位置不对，"
    "最后是通过从原版实体 UV 图集里按坐标取样、再在脚本里拼出箱盖/箱身/锁，才做出一个能接受的版本。"
    "这件事让我意识到：AI 生成图不能替代“有明确规格的素材”，该查原版资源就得查，该按规格绘制就得绘制。"
)

# ---------- 三、AI 编程工具辅助学习与实践 ----------
heading("三、AI 编程工具辅助学习与实践")

heading("3.1 使用场景：什么时候用 AI", 2)
body(
    "我主要在五类场景用 AI：一是解释报错，例如 Vite 在 Windows 沙箱下报 `spawn EPERM`、pytest 报临时目录权限错误、"
    "文件被编辑器占用导致写入失败；二是生成代码骨架，例如一个标准的 FastAPI 路由 + Pydantic 模型 + 测试用例；"
    "三是比较方案，例如“ECharts 全量引入还是按需引入”“统计聚合在 SQL 里做还是 Python 里做”；四是辅助测试，"
    "例如让它根据接口契约生成边界用例（负数金额、超过余额的取出、跨年时区）；五是优化结构，例如把一段重复的卡片样式"
    "抽成公共类、把纯函数从组件里拆出去。"
)
body(
    "项目后期，AI 的使用方式从“问答”变成了“协作”：我们用 Codex 作为主力实现工具（它在多文件改动和命令执行上比较稳），"
    "用 DeepSeek Harness 作为辅助与审查（擅长并行拆任务、跑测试、做多视口截图核对），用 GPT 打磨提示词和文案。"
    "两侧都按多智能体组织工作，具体分工和提示词写法放在 3.3 节说明。"
)

heading("3.2 提示词设计：把“感觉”变成“约束”", 2)
body(
    "我总结出的提示词结构是四段：背景（项目是什么、技术栈、目录约定）、目标（这次要改哪个页面/接口、验收标准）、"
    "约束（不许改哪些文件、必须保持哪些行为、必须遵守的设计令牌）、输出（先给计划再动手、改完跑哪些命令、"
    "附上截图或测试结果）。例如让 AI 统一标题时，我会写：“标题图标 54×54，标题字号 39px、行高 1、字重 900，"
    "图标坐标 x=487/y=259，标题坐标 x=551/y=267，页面内边距 47px 69px；不要改动页面其他样式；改完在 1672 和 1366 两个视口截图，"
    "并输出 DOM 矩形供核对。”这种写法比“把标题弄得和记账页一样”有效得多。"
)
body(
    "另一个有效做法是“给参考图 + 给数值”。只给图，AI 会自由发挥；只给数值，AI 会机械执行；两者一起给，"
    "它才能理解“为什么要 54px”。我还会要求 AI 先输出“改动计划 + 影响文件 + 验证方式”，确认后再执行，"
    "这样能挡掉不少“顺手改坏别处”的情况。"
)

heading("3.3 多智能体协作：在提示词里写“谁来做、做到什么程度”", 2)
body(
    "项目后半程，我把“让 AI 改一处”升级成了“让一组 AI 按分工改一组地方”。原因很直接：页面和接口是并行的活，"
    "单个对话上下文会被来回切换打断，而且一个 agent 同时改前后端容易把共享文件搅乱。于是我在提示词里显式写“调用多智能体”，"
    "把任务拆成几个角色，每个角色只拿自己那份上下文和文件范围，最后由一个角色做汇总与验收。"
)
body(
    "Codex 侧，我的提示词会先声明“这次用多智能体，按下面分工执行”，再列出每个 agent 的名称、职责、可改文件与验收命令。"
    "我在 Codex 里配置并实际使用过的分工智能体包括：右栏素材（Right assets）、右栏 QA（Right qa）、月度储蓄目标"
    "（Monthly savings goal）、纹理前端（Texture frontend）、纹理审查（Texture audit）、QA、视觉（Visual）、测试（Testing）、"
    "前端（Frontend）、后端（Backend）。它们的职责大致如下表，图 3-1 是 Codex 侧智能体列表的截图。"
)
table(
    ["智能体", "主要职责"],
    [
        ("Backend", "后端接口、数据模型、迁移与接口测试"),
        ("Frontend", "前端页面与组件实现（只改指定页面/组件）"),
        ("Testing", "测试用例编写与执行，回归失败项"),
        ("Qa", "整体验收：构建、测试、接口联调与边界数据"),
        ("Visual", "视觉还原：截图对比、坐标与字号核对"),
        ("Right assets", "存钱罐、成就等右栏素材与布局"),
        ("Right qa", "右栏功能的测试与验收"),
        ("Monthly savings goal", "月度储蓄目标功能的实现与校验"),
        ("Texture frontend", "像素纹理、书页与按钮等前端样式"),
        ("Texture audit", "素材来源、许可与命名一致性审查"),
    ],
    widths=[5.4, 10.6],
)
image("report/assets/codex-agents.png", 4.0, "图 3-1　Codex 侧配置的多智能体分工列表（截图）")
body(
    "DeepSeek Harness 侧则是“主智能体 + 子代理/团队成员”的结构：主智能体（Lead）负责拆任务、定写权限和最终验收，"
    "再 spawn 出后端、前端、测试、文档等成员并行推进；每个成员都有明确的写入范围（write scope），共享一份任务板，"
    "完成后回报“改了什么、跑了什么命令、结果如何”，由 Lead 汇总跑一遍全量测试与多视口截图，避免“各自都说自己对了”。"
)
body(
    "下面是我实际用过的一类多智能体提示词（做了精简）。关键点不是把角色名写得花哨，而是把“边界”写死：谁能改哪些文件、"
    "谁负责验证、失败时怎么回报。"
)
code_block(
    """任务：把「往期账单 / 存钱罐 / 成就」三页标题统一到「本月记账」的坐标与字重。
多智能体分工：
- frontend-agent：只改这 3 个页面的 .vue 与 style.css 对应段；禁止重写共享样式文件。
- backend-agent：本次不改代码，只检查接口字段是否被前端误用。
- visual-agent：改完在 1672 / 1366 / 1920 / 420 四视口截图，并输出标题图标的 DOM 矩形。
- qa-agent：跑 npm run build / npm run test / playwright test，汇总失败项与风险。
约束：只做局部替换；不得新增可见说明文字；不得改动其它页面。
验收：图标 54×54 且在 x=487/y=259；标题 39px 且在 x=551/y=267；三条命令全部通过后回报。"""
)
body(
    "多智能体确实提高了并行度，但也带来两个新问题：一是“重复劳动”，两个 agent 可能同时改同一段样式；二是“验收口径不一致”，"
    "一个 agent 说“好了”，另一个说“还差一点”。我的解决方式是三条：一是写权限按文件/目录切分，共享文件只允许一个 agent 写；"
    "二是统一验收口径（同一条命令、同一组坐标、同一批截图视口），不接受“看起来对了”；三是要求每个 agent 回报时附带"
    "命令输出和截图路径，由 Lead 复跑一遍再合并。这三条后来也写进了项目的 `AGENTS.md`。"
)

heading("3.4 如何判断与验证 AI 的回答", 2)
body(
    "我的原则是“不复制、先读、再改、后验”。具体四步：第一步读代码差异，看它改了什么、有没有超出范围；"
    "第二步跑构建和测试（`npm run build`、`npm run test`、`pytest`、`playwright test`），有失败先看失败用例；"
    "第三步跑真实浏览器截图，和参考图逐块对比（书页边界、标题位置、字号、颜色）；第四步用边界数据人工验证，"
    "例如金额输入非数字、取出超过余额、跨月/跨年账目。只有这四步都过了，我才认为 AI 的改动可用。"
)
body(
    "我也遇到过 AI 明显不可靠的情况：它会把样式文件整体重写（导致其它页面错乱）、会在页面里加一行“这个按钮用来……”"
    "的说明文字、会把“看起来一样”当成“数值一致”。所以现在我对“大范围重写”和“新增文案”都保持警惕，"
    "要求它只做最小改动，并且把新增的可见文案列出来给我确认。"
)

heading("3.5 AI 的帮助与局限", 2)
body(
    "帮助最明显的地方是“起步”和“重复劳动”：脚手架、样板 CRUD、测试用例草稿、样式初稿，这些 AI 几秒就能给出，"
    "省下的时间可以投入到设计与验收上。它也很擅长解释报错和给出排查路径，尤其是跨技术栈的问题（前端构建、后端依赖、"
    "数据库连接）。局限也很明显：第一，它对“视觉细节”的理解是文本层面的，很难一次到位；第二，它倾向于“多做一点”，"
    "比如自动加说明文字、自动补占位图，这些“好心”往往需要我再删掉；第三，它不擅长自己发现“改坏了别处”，"
    "所以测试和 diff 审查必须由人来做。"
)
body(
    "有一个反复出现的具体问题值得一提：AI 特别喜欢在一个图标下面加一行小字解释功能（比如“点击这里添加账目”），"
    "字很小、看不清，还占空间，整体看起来很土；它也不太会用信息提示框、导览提示框这类更合适的交互。我的处理方式是"
    "明确禁止“在图标下方新增说明文字”，需要解释时用悬停提示（tooltip）或首次进入的引导，并在验收清单里加一条“检查是否有多余文案”。"
)

heading("3.6 学术诚信与 AI 使用边界", 2)
body(
    "这份报告的分析、项目贡献描述和反思由我本人完成，AI 工具主要用于代码实现辅助、报错解释、测试用例草稿和文字表达优化。"
    "报告中引用的项目数据（接口数量、测试数量、表结构、截图）都来自我实际运行和核对的结果；使用到的开源项目与文档"
    "（FastAPI、SQLAlchemy、Vue、ECharts、Playwright、anthropics/skills 等）在附录中注明来源和用途。"
    "AI 生成的代码在合入前都经过阅读、修改和测试，没有直接把大段生成内容当作自己的分析写进报告。"
)

# ---------- 四、学习成果的未来应用 ----------
heading("四、学习成果的未来应用")

body(
    "第一，课程与科研中的数据处理。我所在的专业方向会接触实验数据和问卷数据，课程里学的字典聚合、文件读写、"
    "异常处理，加上项目里练的“按时间分桶 + 分类汇总”，可以直接用来做实验数据的日/月汇总和简单可视化。"
    "例如把 `/months` 接口的思路套到实验日志上：按天聚合指标、按月出报表，用 matplotlib 或 pandas 出图，"
    "比手工整理 Excel 稳定得多。"
)
body(
    "第二，科研中的脚本工具。项目里用 pytest 固定接口行为、用 Playwright 做多视口截图核对，这两套方法可以迁移到"
    "“实验复现”场景：把数据预处理写成可测试的函数，把绘图脚本写成可重复执行的命令，换台机器也能跑出同样结果。"
    "Alembic 那套“结构变更要留迁移记录”的思想，也可以用在实验数据集的版本管理上。"
)
body(
    "第三，日常生活中的自动化。记账应用本身就是日常工具；除此之外，课程里学的批处理思路可以用来整理文件、"
    "批量重命名、把散落的表格合并成一份汇总表。这次项目让我体会到“先把自己的一件小事自动化，再谈复杂系统”的好处——"
    "需求真实，才愿意为细节较真。"
)
body(
    "第四，团队与工程实践。这次项目第一次让我完整走了一遍“需求 → 设计 → 接口契约 → 实现 → 测试 → 验收 → 文档”的流程，"
    "也第一次和 AI 一起“分工协作”。后面参加课程设计、竞赛或实习时，这套流程可以直接复用：先写契约再写代码、"
    "先定验收标准再让 AI 动手、共享文件只做局部修改、每次改动都跑测试。"
)

# ---------- 五、反思与改进 ----------
heading("五、反思与改进")

heading("5.1 不足", 2)
body(
    "（1）测试不够到位，仍留有 bug。虽然写了 60 多项自动化测试，但覆盖集中在“正常路径”和少量边界，"
    "像并发写入、极端金额、跨年跨月组合、浏览器兼容性这些场景覆盖不足，项目里也确实还存在一些没修完的小问题。"
)
body(
    "（2）与 AI 的沟通不够精确，导致返工。很多需求我是“看着图说感觉”，AI 只能猜；等我发现不对，已经改了好几轮。"
    "根本原因是我没有提前把“视觉规格”和“验收标准”写清楚。"
)
body(
    "（3）部分素材没达到标准。箱子图标前后改了几版仍与预期有差距，音乐/音效素材也只是“有”，谈不上“贴合”。"
    "这说明我们对素材的“规格描述”和“验收方法”还不够专业。"
)
body(
    "（4）适用范围偏窄、使用门槛偏高。目前只做了 Web 版，需要自己装 Node、Python、MySQL，普通用户很难用起来；"
    "也没有考虑手机小程序版本，实际记账场景里“随手记”恰恰发生在手机上。"
)
body(
    "（5）AI 依赖程度偏高，审查能力不足。我估算自己的 AI 依赖大约七成：实现和排错高度依赖 AI，自己独立从零写完整模块"
    "的速度还不够快；对 AI 输出的审查也偏“结果导向”，有时只看了截图和测试通过，没有逐行读代码。"
)
body(
    "（6）交互细节处理不够。AI 喜欢在图标下加一行小字解释，我不会主动用信息提示框和导览提示，导致界面里既有“多余文案”，"
    "又缺少“真正有用的引导”。"
)

heading("5.2 改进计划", 2)
body(
    "（1）建立“需求 → 验收”清单和设计令牌文档。以后每个页面先写清楚：参考图、关键坐标、字号字重、颜色、"
    "交互状态、验收视口；AI 按文档执行，我按清单验收。这样能把返工从“十几次”降到“两三次”。"
)
body(
    "（2）加强测试与审查。给后端补并发与边界用例、给前端补组件交互测试，引入覆盖率统计；每次 AI 改动后先看 diff，"
    "再跑测试，最后人工验证关键路径。"
)
body(
    "（3）补强素材能力。计划用 Seedance 这类图像/视频生成工具按“像素规格”生成素材，再人工筛选与修整；"
    "同时把素材验收标准（尺寸、透明边、像素网格、颜色数）写进文档。"
)
body(
    "（4）融合不同 AI 的优势，用 skill 串联工作流。让一个 AI 作主力实现、另一个作审查与测试，"
    "用 skill/工作流把“实现 → 构建 → 测试 → 截图 → 验收”串起来，减少人工搬运。"
)
body(
    "（5）扩展形态、降低门槛。增加微信小程序或移动端页面，复用同一套后端接口；提供 Docker Compose 一键部署和"
    "演示模式（内置示例数据），让不会配置环境的人也能试用。"
)
body(
    "（6）用“总规范”约束 AI 的多余行为。给 AI 一份总体 markdown：说明允许改哪些目录、禁止新增可见文案、"
    "必须遵守的组件与样式约定、必须跑的验证命令；每次任务只允许在范围内改动，超范围要先说明理由。"
)

# ---------- 六、结语 ----------
heading("六、结语")
body(
    "这门课让我完成了一次比较完整的“从写脚本到做系统”的转变。前几次指定任务教会我语法、容器、函数、文件、异常、类、"
    "库和测试；最后一次自选项目让我把这些零件组装成一个能被人使用的应用，也让我第一次认真思考“怎么和 AI 一起工作”。"
    "项目还有很多不完美的地方——测试没覆盖全、素材不够精致、只做了 Web 端——但正因为不完美，我才清楚下一步该练什么："
    "更精确地描述需求、更严格地审查代码、更系统地验证结果。这大概就是这门课最想让我们带走的东西。"
)

# ---------- 附录 ----------
heading("附录 A　项目结构与技术栈")
table(
    ["层次", "技术", "说明"],
    [
        ("前端框架", "Vue 3 + TypeScript + Vite", "单页应用，六个主页面共用书本外壳"),
        ("前端状态/路由", "Pinia + Vue Router", "auth / settings / achievements 三个 store，六条路由"),
        ("前端图表", "ECharts（按需注册，路由级懒加载）", "统计页四区图表，首屏包从约 749KB 降到约 184KB"),
        ("前端测试", "Vitest + Playwright", "8 个 Vitest 文件（31 项）、2 条 Playwright 冒烟用例"),
        ("后端框架", "Python 3 + FastAPI", "19 个接口，统一 `/api/v1` 前缀"),
        ("后端 ORM", "SQLAlchemy 2 + Alembic", "7 张表、4 个迁移版本"),
        ("数据库", "MySQL 8.4", "DECIMAL(15,2) 金额、外键与唯一约束、索引"),
        ("后端测试", "pytest + TestClient", "7 个测试文件（30 项），SQLite 内存库隔离"),
        ("截图/验收", "Playwright + capture-ui.mjs", "1672/1366/1920/420 四视口截图与 DOM 测量"),
    ],
    widths=[3.4, 6.0, 6.0],
)

heading("附录 B　接口与数据表清单")
body(
    "接口共 19 个（健康检查、注册/登录/当前用户、分类、账目 CRUD、预算、月汇总、统计、成就统计、储蓄汇总/存入/取出/目标、"
    "月份列表）。这里列出与本人负责模块最相关的 7 个：", indent=False
)
table(
    ["方法", "路径", "作用"],
    [
        ("GET", "/api/v1/statistics?period=YYYY|YYYY-MM", "年度 12 月桶 / 月度每日桶，含分类合计"),
        ("GET", "/api/v1/achievements/stats", "成就所需的账目、预算、储蓄事实"),
        ("GET", "/api/v1/savings", "储蓄余额、目标、最近流水"),
        ("POST", "/api/v1/savings/deposits", "存入（内部划转，不计入收支）"),
        ("POST", "/api/v1/savings/withdrawals", "取出（超过余额返回 422）"),
        ("PUT", "/api/v1/savings/goal", "保存储蓄目标"),
        ("GET", "/api/v1/months", "往期账单书架用的月份汇总"),
    ],
    widths=[1.6, 7.8, 6.0],
)
body(
    "数据表 7 张：`users`（账号与时区）、`categories`（分类，按 kind 区分收支）、`transactions`（账目，金额与发生时间）、"
    "`monthly_budgets`（月预算与储蓄目标）、`auth_sessions`（会话）、`savings_entries`（储蓄流水）、`savings_goals`（储蓄目标）。"
    "迁移版本：`0001_initial`、`0002_ledger_core`、`0003_monthly_savings_goal`、`0004_savings`。"
)

heading("附录 C　测试清单与统计")
table(
    ["测试层", "工具", "覆盖内容", "数量"],
    [
        ("后端接口", "pytest", "认证、分类、账目、预算、汇总、统计、成就、储蓄、月份聚合、迁移 SQL", "30 项"),
        ("前端纯函数/组件", "Vitest", "统计桶与图表辅助、成就推导与几何、书架分格、金额显示、设置与鉴权 store", "31 项"),
        ("端到端", "Playwright", "六页导航可达、键盘导航", "2 项"),
        ("人工验收", "浏览器 + 种子数据", "四视口截图对比、边界数据（非数字金额、超额取出、跨月跨年）、存取后余额与流水变化", "逐页记录"),
    ],
    widths=[2.8, 3.2, 8.2, 2.2],
)
body(
    "人工验收的一个具体例子：在存钱罐页存入 10.00，页面余额从 3,450 变为 3,460，最近记录出现“存入 冒烟测试 +10”；"
    "再尝试取出 999,999.00，弹窗提示“取出的金额不能超过当前储蓄余额”；最后取出 10.00，余额回到 3,450。"
    "这类“真实点一遍”的验收，补上了自动化测试覆盖不到的交互与提示文案问题。"
)

heading("附录 D　参考资料与 AI 使用说明")
body("1. 课程指定任务与课堂讲义：Python 基础语法、容器、函数与模块、文件与异常、面向对象、测试基础。", indent=False)
body("2. 项目代码仓库：https://github.com/70ll/blockledger（公开仓库，main 分支，含前端、后端、迁移与测试）。", indent=False)
body("3. 项目内文档：`docs/api-contract.md`、`docs/ui-spec.md`、`docs/test-plan.md`、`docs/history-qa.md`、`docs/savings-qa.md`、`docs/statistics-qa.md`、`docs/achievements-qa.md`、`AGENTS.md`。", indent=False)
body("4. 开源项目与官方文档：FastAPI、SQLAlchemy、Alembic、Vue 3、Vite、Pinia、Vue Router、ECharts、Playwright、pytest、python-docx。", indent=False)
body("5. AI 工具：Codex（主力实现与命令执行，配置了素材/QA/视觉/测试/前端/后端等分工智能体）、DeepSeek Harness（辅助实现、测试与多视口截图核对，采用主智能体 + 子代理/团队成员的协作方式）、GPT（提示词打磨与文案润色）。", indent=False)
body("6. 技能/工作流参考：anthropics/skills 仓库中的通用技能组织方式（用于把“实现 → 构建 → 测试 → 截图 → 验收”串成流程）。", indent=False)
body("说明：AI 生成的代码与样式在合入前均经过本人在浏览器中的实际运行、自动化测试和多视口截图核对；报告正文的分析、项目贡献与反思由本人撰写。", indent=False)

# ---------- 保存 ----------
docx_path = OUT_DIR / "学号_姓名_Python课程设计学习报告.docx"
doc.save(docx_path)

# 统计正文字数（中文字符数）
text = "\n".join(p.text for p in doc.paragraphs)
cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
print(f"saved: {docx_path}")
print(f"chinese characters: {cjk}")
