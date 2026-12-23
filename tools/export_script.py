"""Write script/MSGundam_script.xlsx (not in git: holds the game's Japanese text).
  python -X utf8 tools/export_script.py          (needs openpyxl)

Sheets:
- Movies: every voiced line of the movies (script/movies.tsv): movie, where it plays, time, Japanese, English, note.
- Titles: the stage title cards (script/titles.tsv), also used in the stage-select menu (tools/selectmenu.py).
- Pictures: other on-screen English added (title credit, stage select).
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import paths
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

OUT = os.path.join(paths.ROOT, "script", "MSGundam_script.xlsx")
WHERE = {'ALLDEMO': 'New game: prologue (before Stage 1)', 'STG01': 'Stage 1 intro', 'STG02': 'Stage 2 intro',
         'STG03': 'Stage 3 intro', 'STG05': 'Stage 4 intro (S05.EXE)', 'STG06': 'Stage 5 intro (S06.EXE)',
         'STG07': 'Stage 6 intro (S07.EXE)', 'STG08': 'Stage 7 intro (S08.EXE)', 'STG09': 'Stage 8 intro (S09.EXE)',
         'STG10': 'Stage 9 intro (S10.EXE)', 'STG11': 'Stage 10 intro (S11.EXE)', 'STG12A': 'Stage 11 intro (S12.EXE)',
         'ENDING': 'Ending (after the last stage, S13.EXE)'}


def tsv(name):
    rows = []
    for ln in open(os.path.join(paths.ROOT, 'script', name), encoding='utf-8'):
        if ln.startswith('#') or not ln.strip():
            continue
        rows.append(ln.rstrip('\n').split('\t'))
    return rows


def sheet(wb, title, head, widths, rows):
    ws = wb.create_sheet(title)
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = PatternFill('solid', fgColor='DDDDDD')
    for r in rows:
        ws.append(r)
    for i, w in enumerate(widths):
        ws.column_dimensions[chr(65 + i)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical='top')
    ws.freeze_panes = 'A2'


def main():
    wb = Workbook()
    wb.remove(wb.active)
    mv = [[r[0], WHERE.get(r[0], ''), float(r[1]), float(r[2]), r[3], r[4], r[5] if len(r) > 5 else '']
          for r in tsv('movies.tsv')]
    sheet(wb, 'Movies', ['Movie', 'Where', 'Start (s)', 'End (s)', 'Japanese', 'English', 'Note'],
          [10, 30, 9, 9, 50, 60, 40], mv)
    ti = [[r[0], WHERE.get(r[0], ''), int(r[1]), int(r[2]), r[3], r[4]] for r in tsv('titles.tsv')]
    sheet(wb, 'Titles', ['Movie', 'Where', 'First frame', 'End frame', 'Japanese', 'English'],
          [10, 30, 11, 11, 12, 16], ti)
    sheet(wb, 'Pictures', ['Where', 'Japanese', 'English', 'Tool'], [40, 30, 40, 30], [
        ['Title screen, under the copyright', '', 'Translation by shadwolf-labs', 'tools/titlecredit.py'],
        ['Stage select (SELECT.EXE), stage names', '始動 宿敵 脅威 追撃 苦闘 強襲 追撃 恐怖 謀略 覚醒 脱出',
         'ACTIVATION ARCHENEMY MENACE PURSUIT STRUGGLE ASSAULT PURSUIT TERROR CONSPIRACY AWAKENING ESCAPE',
         'tools/selectmenu.py']])
    wb.save(OUT)
    print(OUT, len(mv), 'movie lines,', len(ti), 'titles')


if __name__ == '__main__':
    main()
