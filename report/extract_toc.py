# -*- coding: utf-8 -*-
"""从导出的 PDF 中提取各章节起始页，写入 toc_pages.json 供第二遍排版回填目录页码。"""

import json
import re
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent
PDF = ROOT / "学号_姓名_Python课程设计学习报告.pdf"

HEADINGS = [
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


def normalize(text: str) -> str:
    return re.sub(r"\s+", "", text)


reader = PdfReader(str(PDF))
pages = [normalize(page.extract_text() or "") for page in reader.pages]
print(f"pages: {len(pages)}")

result: dict[str, int] = {}
for heading in HEADINGS:
    key = normalize(heading.replace("　", " "))
    # 目录页也会出现标题，从第 3 页（正文起点）开始找
    for index in range(2, len(pages)):
        if key and key in pages[index]:
            result[heading.replace("　", " ")] = index + 1
            break

missing = [h for h in HEADINGS if h.replace("　", " ") not in result]
if missing:
    print("missing:", missing)

(ROOT / "toc_pages.json").write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8"
)
print(json.dumps(result, ensure_ascii=False, indent=2))
