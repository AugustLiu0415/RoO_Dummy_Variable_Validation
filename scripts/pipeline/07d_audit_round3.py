"""Third review round (2026-11-04): August re-evaluates the 54 review items left unsure and takes a second look at A287 and A110,
now with the professor's answers of 2026-11-03 beside each pair.

build:  writes audit/audit_review_zh_round3.xlsx from audit/audit_review_zh.xlsx (the second-round marks, not changed) and
        _work/coded/audit_round3_mapping.json (which answers bear on each pair: two independent readers, an adjudicator and a skeptic;
        they did not see August's marks or the earlier rule readings). Refuses to overwrite a workbook that already has marks.
import: copies the marks of the workbook into audit/audit_review_zh.xlsx (a backup is written first). A blank mark leaves the
        second-round mark as it is. Then run 07b_audit_zh_workbook.py import, 07_audit.py score and 07c_audit_summary.py.

Run: /usr/local/bin/python3 _work/07d_audit_round3.py build | import
"""
import datetime
import json
import re
import shutil
import sys
import zipfile
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BASE, CODED  # noqa: E402

ZH = BASE / 'audit/audit_review_zh.xlsx'
OUT = BASE / 'audit/audit_review_zh_round3.xlsx'
MAPPING = CODED / 'audit_round3_mapping.json'
DOCX = BASE / 'to_professor_2026_11_02/进一步核查_教授答复_2026_11_03.docx'
SECOND_LOOK = ['A287', 'A110']
SHEET_MAIN, SHEET_SECOND = '54对', 'A287_A110'
MARK, NOTE = '本次判断', '本次备注'

GROUPS = [('核查5', '核查 5：成品裁改'), ('核查7', '核查 7：合成纤维回熔'), ('核查8', '核查 8：肉和活动物的饲料路线'),
          ('核查2', '核查 2：馅料路线'), ('核查1', '核查 1：第 82–83 章'), ('核查12', '核查 12：无缝钢管（教授留待讨论）'),
          ('核查9', '核查 9：第 4 条门槛（教授没有直接回答）'), ('', '教授的答复没有涉及')]
RELATION = {'settled': '教授的话直接定', 'bears': '相关，但要推断', 'pending': '教授未定', 'none': '没有涉及'}
ORDER = {'settled': 0, 'bears': 1, 'pending': 2, 'none': 3}
LABELS = ['核查 1', '核查 2', '核查 3', '核查 4', '核查 5', '核查 6', '核查 7', '核查 8', '核查 9（下一批的做法）', '核查 10', '核查 11',
          '核查 12（适用范围）', '核查 12（第 3 条本身）']
COLS = [('序号', 5), ('audit_id', 7), ('投入品', 26), ('产出品', 26), ('终稿', 10), (MARK, 8), (NOTE, 18), ('分组', 14),
        ('要判断的点', 26), ('教授原话', 24), ('和答复的关系', 10), ('答复指向', 7), ('怎么读（AI）', 32),
        ('Claude 审核', 6), ('Claude 路线', 9), ('Claude 理由', 32), ('Codex 审核', 6), ('Codex 路线', 9), ('Codex 理由', 32),
        ('编码来源', 10), ('HS版本', 7), ('规则阅读（答复前）', 7), ('说明（答复前）', 30)]
HEADER = PatternFill('solid', fgColor='D9E2F3')
INPUT_HEAD = PatternFill('solid', fgColor='FFE699')
INPUT = PatternFill('solid', fgColor='FFF9DB')
BAND = PatternFill('solid', fgColor='F2F5FA')


def text_of(run):
    return ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', run))


def prof_answers():
    """the professor's red answers, verbatim from the docx, each with the question it answers"""
    x = zipfile.ZipFile(DOCX).read('word/document.xml').decode('utf8')
    out = []
    for p in re.findall(r'<w:p[ >].*?</w:p>', x, flags=re.S):
        runs = re.findall(r'<w:r[ >].*?</w:r>', p, flags=re.S)
        red = ''.join(text_of(r) for r in runs if 'w:color w:val="EE0000"' in r)
        if red.strip():
            out.append((''.join(text_of(r) for r in runs if 'w:color w:val="EE0000"' not in r).strip(), red.strip()))
    assert len(out) == len(LABELS), f'{len(out)} red answers, expected {len(LABELS)}'
    return [(lab, q, a) for lab, (q, a) in zip(LABELS, out)]


def read_marks(path=None):
    z = pd.concat([pd.read_excel(path or ZH, sheet_name=n, dtype=str).fillna('').assign(sheet=n) for n in ('红', '黄')])
    return z.set_index('audit_id')


def answer_text(item, verbatim):
    if not item['questions']:
        return '—'
    parts = []
    for q in item['questions']:
        n = q.replace('核查', '').strip()
        if n == '9':
            parts.append('（没有直接回答）')
        elif n == '12':
            parts.append('明日讨论')
        else:
            parts.append(verbatim[f'核查 {n}'])
    return '；'.join(parts)


def final_text(x):
    dv = x['终稿 DV']
    head = dv + (' + 不确定' if dv == '1' and x['uncertain'] == '1' else '')
    return head if x['终稿路线'] in ('', '—') else f"{head}\n{x['终稿路线']}"


def group_of(item):
    tags = [q.replace(' ', '') for q in item['questions']]
    return next((g for g in GROUPS if g[0] in tags), GROUPS[-1])


def row_for(i, a, x, item, verbatim, previous=False):
    row = [i, a, f"{x['投入 HS6']}\n{x['投入品']}", f"{x['产出 HS6']}\n{x['产出品']}", final_text(x)]
    if previous:
        row.append(x['August 判断'])
    row += [None, None, group_of(item)[1], item['key_fact_zh'], answer_text(item, verbatim), RELATION[item['status']],
            item['implied_value'] if item['implied_value'] != 'none' else '—', item['reason_zh'],
            x['Claude 判断'], x['Claude 路线'], x['Claude 理由'], x['Codex 判断'], x['Codex 路线'], x['Codex 理由'],
            x['编码来源'], x['HS版本'], x['规则阅读'], x['说明']]
    return row


def write_sheet(wb, name, rows, cols, first_data_col_after_mark):
    s = wb.create_sheet(name)
    s.append([c for c, _ in cols])
    for r in rows:
        s.append(r)
    names = [c for c, _ in cols]
    mark, note, grp = names.index(MARK) + 1, names.index(NOTE) + 1, names.index('分组') + 1
    for i, (_, w) in enumerate(cols, 1):
        c = s.cell(1, i)
        s.column_dimensions[c.column_letter].width = w
        c.font = Font(bold=True)
        c.fill = INPUT_HEAD if i in (mark, note) else HEADER
        c.alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
    s.row_dimensions[1].height = 34
    band, last = False, None
    for row in s.iter_rows(min_row=2):
        g = row[grp - 1].value
        if g != last:
            band, last = not band, g
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
            if c.column in (mark, note):
                c.fill = INPUT
            elif band:
                c.fill = BAND
    dv = DataValidation(type='list', formula1='"1,0,unsure"', allow_blank=True, showErrorMessage=True,
                        errorTitle=MARK, error='请填 1、0 或 unsure')
    s.add_data_validation(dv)
    col = s.cell(1, mark).column_letter
    dv.add(f'{col}2:{col}{s.max_row}')
    s.freeze_panes = s.cell(2, first_data_col_after_mark)
    s.auto_filter.ref = s.dimensions
    return s, col


def build():
    if OUT.exists():
        for name in (SHEET_MAIN, SHEET_SECOND):
            d = pd.read_excel(OUT, sheet_name=name, dtype=str).fillna('')
            if d[MARK].str.strip().any() or d[NOTE].str.strip().any():
                sys.exit(f'{OUT.name} already has marks on sheet {name}; not overwritten')
    Z = read_marks()
    M = {x['audit_id']: x for x in json.load(open(MAPPING))}
    unsure = [a for a in Z.index if Z.loc[a, 'August 判断'].strip().lower() == 'unsure']
    assert len(unsure) == 54, len(unsure)
    assert set(M) == set(unsure) | set(SECOND_LOOK), sorted(set(M) ^ (set(unsure) | set(SECOND_LOOK)))
    answers = prof_answers()
    verbatim = {lab: a for lab, _, a in answers}
    verbatim['核查 12'] = verbatim['核查 12（适用范围）']
    verbatim['核查 9'] = verbatim['核查 9（下一批的做法）']
    rank = {g[0]: i for i, g in enumerate(GROUPS)}
    keyed = sorted(unsure, key=lambda a: (rank[group_of(M[a])[0]], ORDER[M[a]['status']], M[a]['implied_value'], a))
    main = [row_for(i, a, Z.loc[a], M[a], verbatim) for i, a in enumerate(keyed, 1)]
    second = [row_for(i, a, Z.loc[a], M[a], verbatim, previous=True) for i, a in enumerate(SECOND_LOOK, 1)]

    wb = Workbook()
    ws = wb.active
    ws.title = '说明'
    s1, col1 = write_sheet(wb, SHEET_MAIN, main, COLS, 7)
    cols2 = COLS[:5] + [('上一轮判断', 7)] + COLS[5:]
    s2, col2 = write_sheet(wb, SHEET_SECOND, second, cols2, 8)
    a = wb.create_sheet('教授答复')
    a.append(['编号', '问题原文', '教授原话'])
    for lab, q, t in answers:
        a.append([lab, q, t])
    a.append(['核查 9（鲜鱼肉作饲料）', '030411、030412、030419（鲜或冷藏的鱼片和鱼肉）→ 养殖鱼或甲壳类的 99 对，要不要按形态分。', '（没有直接回答）'])
    a.append(['核查 9（第 4 条的门槛）', '"可以想象"是否要求有真实的产品类型。', '（没有直接回答）'])
    a.append(['问卷 1(a)，11-02', '主要不是钢、只含少量钢零件的成品 → 无缝钢管。只涉及 Claude 判 0、Codex 判 1 的对子；两位 coder 都判 1 的 6,530 对写明"本题不涉及"。', '选 A：记 1 并标"不确定"'])
    a.append(['问卷 1(b)，11-02', '从器件中拆出少量材料用于炼钢或钢管。只涉及 Claude 判 0、Codex 判 1 的对子。', '选 A：记 1 并标"不确定"'])
    for col, w in zip('ABC', (22, 80, 44)):
        a.column_dimensions[col].width = w
    for c in a[1]:
        c.font = Font(bold=True)
        c.fill = HEADER
    for row in a.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    a.freeze_panes = 'A2'

    info = [['PTA 11–15 准确率审核：第三轮复核（2026-11-04）'], [''],
            ['做什么', f'先看"{SHEET_MAIN}"，再看"{SHEET_SECOND}"。在黄色的"{MARK}"列填 1、0 或 unsure，需要时写备注。填好后保存，告诉 Claude。留空表示保持上一轮的标记（这 54 对上一轮都是 unsure）。'],
            ['填什么', '这一对的真实值：这个投入品能不能用来做这个产出品。可以把教授 11-02、11-03 的答复算进去。'],
            ['进度', f"=\"54 对已填 \"&COUNTA('{SHEET_MAIN}'!{col1}2:{col1}{s1.max_row})&\"，A287 和 A110 已填 \"&COUNTA('{SHEET_SECOND}'!{col2}2:{col2}{s2.max_row})"],
            ['仍然判不了', '填 unsure。计分时 unsure 不进点估计，只影响范围。教授 11-03 说"对于个别例子确实存在分歧且无法判定的话可以采用1+不确定的方式"，但这句是回答下一批筛查时说的，所以这里没有把判不了自动算成 1。如果您认为属于这种情况，填 unsure，备注写"无法判定"，计分时可以另外报告一行。'],
            ['行的顺序', '按分组排列，同一类对子可以一起看。"教授答复"这一页有问题和教授的原话。'],
            ['和答复的关系', '教授的话直接定：对子明显落在问题和答复之内，只靠原话就有值（54 对中 3 对）。相关，但要推断：答复有关，但用到这一对要多走一步，"怎么读"写明这一步。教授未定：教授留待讨论（核查 11、12）或没有直接回答（核查 9 的鲜鱼肉和第 4 条门槛）。没有涉及：只能按现有规则和实际判断。核查 5 问的是一般情况，所以鞋、玻璃器这类"相关，但要推断"的对子也可以争辩。'],
            ['答复指向', '教授的话对这一对的真实值指向 1 还是 0；"—"表示没有指向。指向 0 的不一定要填 0，这一列只是 AI 的读法。'],
            ['AI 写的列', '"要判断的点"、"和答复的关系"、"答复指向"、"怎么读"由 AI 读教授的原话得出：两个 agent 分别读，一个裁决，一个专门反驳。它们没有看过您的标记和上一轮的规则阅读。只供参考，以您的判断为准。'],
            ['核查 12 的 13 对', '教授写"明日讨论"。可以等讨论后再填，也可以现在按实际判断填。'],
            ['复制的对子', '编码来源是"直接复制"的对子（包括 A287、A110），您的标记只影响准确率，不改终稿 DV，因为已交付的编码不重判。'],
            ['两位审核者', 'Claude 审核、Codex 审核读的是 10 月 30 日的规则，不含教授 11-02、11-03 的答复。'],
            ['答复前的列', '"规则阅读（答复前）"和"说明（答复前）"写于教授 11-03 答复之前，当时看过终稿和审核者的答案，不是盲审。'],
            ['文件', '这份表不改动 audit_review_zh.xlsx 里上一轮的标记。您说填好后，Claude 才导入，导入前会备份。']]
    for row in info:
        ws.append(row)
    ws['A1'].font = Font(bold=True, size=13)
    ws.column_dimensions['A'].width = 14
    ws.column_dimensions['B'].width = 110
    for row in ws.iter_rows(min_row=3):
        row[0].font = Font(bold=True)
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    wb.calculation.fullCalcOnLoad = True
    wb.save(OUT)
    print(f'{OUT.name}: {len(main)} + {len(second)} pairs')


def import_marks():
    z = pd.concat([pd.read_excel(OUT, sheet_name=n, dtype=str).fillna('') for n in (SHEET_MAIN, SHEET_SECOND)]).set_index('audit_id')
    mark = z[MARK].str.strip().str.lower()
    bad = z.index[~mark.isin(['', '1', '0', 'unsure'])]
    assert not len(bad), f'{MARK} must be 1, 0, unsure or empty: {sorted(bad)}'
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    shutil.copy(ZH, ZH.with_name(f'audit_review_zh_backup_{stamp}.xlsx'))
    wb = load_workbook(ZH)
    done, changes = set(), []
    for name in ('红', '黄'):
        ws = wb[name]
        head = {c.value: c.column for c in ws[1]}
        for row in range(2, ws.max_row + 1):
            a = ws.cell(row, head['audit_id']).value
            if a not in z.index:
                continue
            done.add(a)
            cell, nc = ws.cell(row, head['August 判断']), ws.cell(row, head['August 备注'])
            if mark[a]:
                old = str(cell.value if cell.value is not None else '').strip().lower()
                if old != mark[a]:
                    changes.append((a, old, mark[a]))
                cell.value = int(mark[a]) if mark[a] in ('0', '1') else mark[a]
            if z.loc[a, NOTE].strip():
                nc.value = '；'.join(t for t in (str(nc.value or ''), z.loc[a, NOTE].strip()) if t)
    assert done == set(z.index), sorted(set(z.index) - done)
    wb.save(ZH)
    print(f'{(mark != "").sum()} of {len(z)} marked, {len(changes)} changed from the second round: {changes}')
    print('next: 07b_audit_zh_workbook.py import, 07_audit.py score, 07c_audit_summary.py')


if __name__ == '__main__':
    {'build': build, 'import': import_marks}[sys.argv[1]]()
