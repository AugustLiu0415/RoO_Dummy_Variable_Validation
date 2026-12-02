"""Chinese workbook of the audit review items, so that August can mark them (same purpose as PTA_6_10/_work/07b).

Reads audit/audit_review.xlsx (07_audit.py compare) and _work/coded/audit_review_zh.json (Chinese goods names and auditors'
reasons, translated by AI and checked against the English by a second AI; two readings of the rules that see the final code and
the auditors' answers, so they are not blind).

build:  writes audit/audit_review_zh.xlsx: 说明, 红 (both auditors differ from the final code), 黄 (the auditors differ
        from each other). August fills 'August 判断' (1, 0, unsure) and 'August 备注'. Marks already in either file are kept.
import: copies the marks into audit/audit_review.xlsx, the file 07_audit.py score reads (a backup is written first).

Run: /usr/local/bin/python3 _work/07b_audit_zh_workbook.py build | import
"""
import datetime
import json
import shutil
import sys
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, str(Path(__file__).resolve().parent))
from config import BASE, CODED  # noqa: E402

REVIEW = BASE / 'audit/audit_review.xlsx'
OUT = BASE / 'audit/audit_review_zh.xlsx'
ROUTE = {'same_good': '同一商品', 'forward': '直接加工', 'ingredient': '原料/工艺投入', 'component': '零部件',
         'reconstitute': '还原', 'mixture': '混合物成分', 'recycle_waste': '废料回收', 'recycle_direct': '直接回熔',
         'feed': '饲料', 'sibling_intermediate': '中间品平行品', 'none': '—', '': '—'}
SOURCE = {'ai_first': 'AI 编码（第一轮）', 'ai_own': 'AI 编码（本身版本）', 'ai_concord': 'AI 编码（第一轮对照）',
          'exact_copy': '直接复制', 'rule_textile': '纺织规则'}
GROUP = {'R1': '红一：终稿 1（回熔口径），两位审核者都判 0',
         'R2': '红二：终稿 1（其他路线），两位审核者都判 0',
         'R3': '红三：复制的 0，两位审核者都判 1',
         'R4': '红四：纺织规则的 0，两位审核者都判 1',
         'Y1': '黄一：终稿 1（回熔口径），审核者意见不同',
         'Y2': '黄二：终稿 1（其他路线），审核者意见不同',
         'Y3': '黄三：终稿 0，审核者意见不同',
         'Y4': '黄四：纺织规则，审核者意见不同'}
COLS = [('序号', 6), ('audit_id', 8), ('复核类别', 24), ('编码来源', 12), ('HS版本', 8), ('投入 HS6', 9), ('投入品', 30),
        ('产出 HS6', 9), ('产出品', 30), ('终稿 DV', 6), ('终稿路线', 11), ('uncertain', 8),
        ('Claude 判断', 7), ('Claude 路线', 11), ('Claude 理由', 36), ('Codex 判断', 7), ('Codex 路线', 11),
        ('Codex 理由', 36), ('规则阅读', 8), ('性质', 12), ('依据', 12), ('说明', 34),
        ('August 判断', 9), ('August 备注', 24)]
FILL = {'R': 'F8D7DA', 'Y': 'FFF3CD'}


def old_marks():
    """marks already in the Chinese workbook, or else in audit_review.xlsx (never lost on a rebuild)"""
    r = pd.read_excel(REVIEW, dtype=str).fillna('').set_index('audit_id')
    marks = {a: (r.August_dv[a], r.August_note[a]) for a in r.index if r.August_dv[a] or r.August_note[a]}
    if OUT.exists():
        for name in ('红', '黄'):
            z = pd.read_excel(OUT, sheet_name=name, dtype=str).fillna('')
            for x in z.itertuples(index=False):
                d = x._asdict() if False else dict(zip(z.columns, x))
                if d['August 判断'] or d['August 备注']:
                    marks[d['audit_id']] = (d['August 判断'], d['August 备注'])
    return marks


def build():
    zh = json.load(open(CODED / 'audit_review_zh.json'))
    r = pd.read_excel(REVIEW, dtype=str).fillna('').set_index('audit_id')
    review = r.index[~r.status.str.startswith('3')]
    assert set(review) == set(zh), f'review items differ: {sorted(set(review) ^ set(zh))}'
    marks = old_marks()
    rows = []
    for a, z in sorted(zh.items(), key=lambda t: (t[1]['grp'], t[1]['order'])):
        x = r.loc[a]
        mk = marks.get(a, ('', ''))
        rows.append([0, a, GROUP[z['grp']], SOURCE[x.family], x.hs_vintage, x.input_hs6, z['input_zh'], x.output_hs6,
                     z['output_zh'], int(x.final_DV), ROUTE[x.final_route], int(x.final_uncertain),
                     int(x.claude_dv), ROUTE[x.claude_route], z['claude_zh'],
                     int(x.codex_dv), ROUTE[x.codex_route], z['codex_zh'],
                     z['reading'], z['nature'], z['rule_ref'], z['note'], mk[0], mk[1]])
    A = pd.DataFrame(rows, columns=[c for c, _ in COLS])
    wb = Workbook()
    ws = wb.active
    ws.title = '说明'
    red, yellow = A[A.复核类别.str.startswith('红')], A[A.复核类别.str.startswith('黄')]
    info = [['PTA 11–15 准确率审核：复核表（2026-11-02）'], [''],
            ['做什么', f'看"红"和"黄"两页共 {len(A)} 对，在"August 判断"列填这一对的真实值：1、0 或 unsure；有需要就写备注。填好后保存并告诉 Claude。'],
            ['红页', f'{len(red)} 对：两位审核者意见相同，但与终稿不同。'],
            ['黄页', f'{len(yellow)} 对：两位审核者意见不同。'],
            ['其余对子', '样本 303 对中其余的 223 对，两位审核者都与终稿一致，视为正确，不用看。'],
            ['规则阅读', '另外两个 AI（都是 Claude）读 Coding_Rules_2026_10_30.md 后的判断。它们看不到彼此的判断，但看过终稿和两位审核者的答案，不是盲审。两者相同时显示判断（1 或 0）；不同或看不准时显示"看不准"。只供参考，以您的判断为准。'],
            ['性质', '终稿符合规则：审核者读错了。规则后来变了：复制的编码早于 I.9，现在按 I.9 会是另一个值（教授决定已交付的编码不重判）。编码有误：按当时的规则也不对。待教授定：取决于已问教授的问题，或规则有冲突。'],
            ['复制的对子', '红三和黄三的复制对子，请在备注中写明是"规则后来变了"还是"编码错了"。计分时会分别报告：复制的编码早于 I.9，却按 I.9 审。'],
            ['翻译', '商品名称和审核者的理由由 AI 翻译，并由另一个 AI 对照英文核对；如有出入，以英文为准（audit/audit_review.xlsx）。']]
    for row in info:
        ws.append(row)
    ws['A1'].font = Font(bold=True, size=13)
    ws.column_dimensions['A'].width = 14
    ws.column_dimensions['B'].width = 110
    for row in ws.iter_rows(min_row=3):
        row[0].font = Font(bold=True)
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    for name, d, key in (('红', red, 'R'), ('黄', yellow, 'Y')):
        s = wb.create_sheet(name)
        s.append([c for c, _ in COLS])
        for i, (_, row) in enumerate(d.iterrows(), 1):
            s.append([i] + list(row)[1:])
        for i, (_, w) in enumerate(COLS, 1):
            s.column_dimensions[s.cell(1, i).column_letter].width = w
            s.cell(1, i).font = Font(bold=True)
            s.cell(1, i).fill = PatternFill('solid', fgColor='D9E2F3')
            s.cell(1, i).alignment = Alignment(wrap_text=True, vertical='center', horizontal='center')
        f = PatternFill('solid', fgColor=FILL[key])
        mark = [c for c, _ in COLS].index('August 判断') + 1
        for row in s.iter_rows(min_row=2):
            for c in row:
                c.alignment = Alignment(wrap_text=True, vertical='top')
                if c.column not in (mark, mark + 1):
                    c.fill = f
        dv = DataValidation(type='list', formula1='"1,0,unsure"', allow_blank=True, showErrorMessage=True,
                            errorTitle='August 判断', error='请填 1、0 或 unsure')
        s.add_data_validation(dv)
        col = s.cell(1, mark).column_letter
        dv.add(f'{col}2:{col}{s.max_row}')
        s.freeze_panes = 'C2'
        s.auto_filter.ref = s.dimensions
    wb.save(OUT)
    print(f'{OUT.name}: 红 {len(red)}, 黄 {len(yellow)}; marks kept {sum(1 for a in A.audit_id if a in marks)}')


def import_marks():
    z = pd.concat([pd.read_excel(OUT, sheet_name=n, dtype=str).fillna('') for n in ('红', '黄')])
    z = z.set_index('audit_id')
    bad = z.index[~z['August 判断'].str.strip().str.lower().isin(['', '1', '0', 'unsure'])]
    assert not len(bad), f'August 判断 must be 1, 0, unsure or empty: {sorted(bad)}'
    stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
    shutil.copy(REVIEW, REVIEW.with_name(f'audit_review_backup_{stamp}.xlsx'))
    wb = load_workbook(REVIEW)
    ws = wb.active
    head = {c.value: c.column for c in ws[1]}
    n = 0
    for row in range(2, ws.max_row + 1):
        a = ws.cell(row, head['audit_id']).value
        if a in z.index:
            ws.cell(row, head['August_dv']).value = z.loc[a, 'August 判断'].strip().lower() or None
            ws.cell(row, head['August_note']).value = z.loc[a, 'August 备注'] or None
            n += bool(z.loc[a, 'August 判断'].strip())
    wb.save(REVIEW)
    print(f'{n} of {len(z)} review items marked; now run 07_audit.py score')


if __name__ == '__main__':
    {'build': build, 'import': import_marks}[sys.argv[1]]()
