# -*- coding: utf-8 -*-
"""Инфографика книги «ИИ-разработка продуктов», холст 1080x1350.

Цвет несёт смысл, как во всей «Библиотеке Датаиста»: оранжевый — человек,
фиолетовый — ИИ, серый — код и системы. Шрифты: Inter Display, Inter, JetBrains Mono.
Запуск: python3 tools/draw.py <папка svg> <папка woff2> [имена функций]
В build/svg ложатся лёгкие SVG для страницы, в infographics/ — те же рисунки со шрифтами внутри
(для этого нужны fonttools и brotli).
"""
import base64, io, math, os, sys
from PIL import ImageFont

OUT = sys.argv[1]
PACK = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'infographics')
FONT_DIR = sys.argv[2]
os.makedirs(OUT, exist_ok=True)

INK, INK2, MUTED, HAIR, PANEL, WHITE = '#0B0B10', '#5E5B6B', '#A7A4B3', '#D9D7E0', '#F5F4F8', '#FFFFFF'
AI, AI_D, AI3, AI2, AI1 = '#8F00F5', '#5B00A3', '#C28AFF', '#E2C7FF', '#F3E8FF'
HU, HU_D, HU3, HU2, HU1 = '#EE9118', '#A65900', '#F8BE73', '#FCDDB0', '#FFF1DE'
CODE = '#6F6C7E'
# тёмная плашка: не больше одной на модуль
DK, DK_AI, DK_HU, DK_INK2 = '#0B0B10', '#A033FF', '#F59A22', '#BDB9CC'
W, H, M = 1080, 1350, 72

HALO = ' style="paint-order:stroke" stroke="#ffffff" stroke-width="14" stroke-linejoin="round"'
CAP = ' stroke-linecap="round" stroke-linejoin="round"'
_f = {}
USED = {}          # какие буквы каких шрифтов понадобились рисунку
FILE = {'Inter': 'inter', 'Display': 'interdisplay', 'Mono': 'mono'}
CSS = {'Inter': "Inter, Arial, sans-serif", 'Display': "'Inter Display', Inter, Arial, sans-serif",
       'Mono': "'JetBrains Mono', Consolas, monospace"}
def width(s, size, weight=500, fam='Inter'):
    k = (fam, weight)
    if k not in _f:
        _f[k] = ImageFont.truetype(f'{FONT_DIR}/{FILE[fam]}-{weight}.woff2', 200)
    return _f[k].getlength(s) * size / 200

def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')

def T(x, y, s, size=34, fill=INK, weight=500, anchor='start', fam='Inter', lh=1.28, extra=''):
    """Текст; список строк даёт несколько строк с шагом lh."""
    lines = s if isinstance(s, list) else [s]
    USED.setdefault((fam, weight), set()).update(''.join(lines))
    f = CSS[fam]
    out = [f'<text x="{x:.1f}" y="{y:.1f}" font-family="{f}" font-size="{size}" font-weight="{weight}" '
           f'fill="{fill}" text-anchor="{anchor}"{extra}>']
    for i, l in enumerate(lines):
        dy = 0 if i == 0 else size * lh
        out.append(f'<tspan x="{x:.1f}" dy="{dy:.1f}">{esc(l)}</tspan>')
    out.append('</text>')
    return ''.join(out)

def title(num, lines, fill=INK, numfill=INK2, size=82):
    lines = lines if isinstance(lines, list) else [lines]
    return (T(M, 106, num, 32, numfill, 700, fam='Mono') +
            T(M, 202, lines, size, fill, 800, fam='Display', lh=1.03, extra=' letter-spacing="-2.2"'))

def badge(x, y, s, fill, ink, r=25, size=30):
    """Круглая метка с цифрой или знаком."""
    return circ(x, y, r, fill) + T(x, y + size * .36, s, size, ink, 700, 'middle', fam='Mono')

def key(items, y=None, ink=INK2):
    """Легенда ролей в правом верхнем углу, на строке с номером."""
    s, x = '', W - M
    for name, col in reversed(items):
        x -= width(name, 28, 500)
        s += T(x, y or 106, name, 28, ink, 500)
        x -= 34
        s += rect(x, (y or 106) - 21, 22, 22, col, r=5)
        x -= 30
    return s

def foot(lines, fill=INK, y=None, size=38, weight=500):
    lines = lines if isinstance(lines, list) else [lines]
    y = y or (H - 66 - (len(lines) - 1) * size * 1.28)
    return T(M, y, lines, size, fill, weight)

def rect(x, y, w, h, fill='none', stroke='none', sw=0, r=0, extra=''):
    return (f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{r}" fill="{fill}" '
            f'stroke="{stroke}" stroke-width="{sw}"{extra}/>')

def circ(x, y, r, fill='none', stroke='none', sw=0, extra=''):
    return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'

def line(x1, y1, x2, y2, stroke=INK, sw=3, extra=''):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'

def path(d, fill='none', stroke='none', sw=0, extra=''):
    return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"{extra}/>'

def save(name, alt, body, bg=WHITE, defs=''):
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" '
           f'aria-label="{esc(alt)}">'
           f'<title>{esc(alt)}</title>'
           + (f'<defs>{defs}</defs>' if defs else '') +
           rect(0, 0, W, H, bg) + body + '</svg>\n')
    with open(f'{OUT}/{name}.svg', 'w', encoding='utf-8') as fh:
        fh.write(svg)
    pack = svg.replace('</title>', f'</title><style>{faces()}</style>', 1)
    with open(f'{PACK}/{name}.svg', 'w', encoding='utf-8') as fh:
        fh.write(pack)
    print(name, len(svg), len(pack))


def faces():
    """@font-face только с теми буквами, которые есть на рисунке."""
    from fontTools import subset, ttLib
    css = ''
    for (fam, weight), chars in sorted(USED.items()):
        opt = subset.Options(flavor='woff2', layout_features=['kern', 'liga', 'calt', 'ccmp', 'locl', 'tnum'])
        font = ttLib.TTFont(f'{FONT_DIR}/{FILE[fam]}-{weight}.woff2', recalcTimestamp=False)
        sub = subset.Subsetter(opt)
        sub.populate(unicodes=map(ord, chars | {' '}))
        sub.subset(font)
        buf = io.BytesIO()
        subset.save_font(font, buf, opt)
        family = CSS[fam].split(',')[0].strip("'")
        css += (f"@font-face{{font-family:'{family}';font-weight:{weight};"
                f"src:url(data:font/woff2;base64,{base64.b64encode(buf.getvalue()).decode()})}}")
    USED.clear()
    return css


# ---------------------------------------------------------------- 1.6
def phrasebook():
    b = title('1.6', ['Вычеркните', 'каждое «бы»']) + key([('спрашивает человек', HU)])
    rows = [(('Вы ', 'бы', ' купили такой сервис?'), ['Что вы уже пробовали', 'и сколько заплатили?']),
            (('Вам это было ', 'бы', ' полезно?'), ['Покажите, как делали', 'это в последний раз']),
            (('Вы ', 'бы', ' пользовались каждый день?'), ['Когда вы открывали', 'эту таблицу на неделе?'])]
    y = 396
    for i, ((a, by, c), good) in enumerate(rows):
        if i:
            b += line(M, y - 66, W - M, y - 66, HAIR, 2)
        b += T(M, y, a + by + c, 40, INK2, 400)
        xa = M + width(a, 40, 400); w = width(by, 40, 400)
        b += line(xa - 7, y - 4, xa + w + 7, y - 20, HU, 10, CAP)
        b += T(M, y + 78, good, 58, INK, 800, fam='Display', lh=1.1, extra=' letter-spacing="-1.2"')
        y += 270
    b += foot(['Про будущее отвечают из вежливости,', 'про прошлое вспоминают факты.'], y=1218)
    save('1-6-phrasebook',
         'Три вопроса с зачёркнутым «бы» и три замены. Вместо «вы бы купили» — «что вы уже пробовали и сколько заплатили». '
         'Вместо «вам было бы полезно» — «покажите, как делали это в последний раз». Вместо «вы бы пользовались» — «когда вы открывали эту таблицу».', b)


# ---------------------------------------------------------------- 1.10
def cheapest_test():
    b = title('1.10', ['Идите вверх,', 'а не вправо'])
    X = {'час': 262, 'день': 366, 'неделя': 506, 'месяц': 664, 'полгода': 836}
    Y = {'деньги': 470, 'время': 646, 'клик': 800, 'слова': 940}
    base = 1130
    # площадь круга = рабочие часы: 1, 8, 40, 160, 960
    k = 172 / math.sqrt(960)
    R = {h: k * math.sqrt(v) for h, v in {'час': 1, 'день': 8, 'неделя': 40, 'месяц': 160, 'полгода': 960}.items()}
    b += T(M, 378, 'Что отдаёт вам человек', 34, INK, 700)
    for name, y in Y.items():
        b += line(222, y, W - M, y, HAIR, 2)
        b += T(M, y + 12, name, 34, INK2, 500)
    b += line(222, base, W - M, base, INK, 3)
    for name, x in X.items():
        b += line(x, base, x, base + 12, INK, 3)
        b += T(x, base + 50, name, 34, INK, 500, 'middle')
    b += T(W - M, base + 98, 'Сколько тратите вы', 34, INK, 700, 'end')
    cx, cy = X['полгода'], base - R['полгода'] - 5
    b += circ(cx, cy, R['полгода'], CODE)
    b += T(cx, cy - 32, ['Готовый', 'продукт без', 'проверки'], 38, WHITE, 600, 'middle', lh=1.2)
    pts = [(X['час'], Y['слова']), (X['день'], Y['клик']), (X['неделя'], Y['время']), (X['неделя'], Y['деньги'])]
    b += path('M' + ' L'.join(f'{x},{y}' for x, y in pts), 'none', HU, 8, CAP)
    b += circ(X['час'], Y['слова'], 11, HU)
    b += circ(X['день'], Y['клик'], R['день'], HU)
    b += circ(X['неделя'], Y['время'], R['неделя'], HU)
    b += circ(X['неделя'], Y['деньги'], R['неделя'] + 13, WHITE, HU, 6) + circ(X['неделя'], Y['деньги'], R['неделя'], HU)
    b += circ(X['месяц'], Y['деньги'], R['месяц'], WHITE, MUTED, 5)
    b += T(X['час'] + 30, Y['слова'] + 12, 'опрос «купили бы?»', 34, extra=HALO)
    b += T(X['день'] + 34, Y['клик'] + 12, 'лендинг с кнопкой', 34, extra=HALO)
    b += T(X['неделя'] + 52, Y['время'] + 12, 'услуга вручную', 34, extra=HALO)
    b += T(X['неделя'] - 68, Y['деньги'] + 12, 'предоплата', 34, INK, 800, 'end', extra=HALO)
    b += T(X['месяц'] + 90, Y['деньги'] + 12, 'платный пилот', 34, extra=HALO)
    b += T(M, H - 44, 'Площадь круга — рабочие часы: 1, 8, 40, 160, 960', 30, INK2, 400)
    save('1-10-cheapest-test',
         'Карта проверок идеи: чем правее, тем дороже вам, чем выше, тем больше отдаёт человек. '
         'Предоплата стоит неделю и доказывает деньгами, готовый продукт без проверки стоит полгода и не доказывает ничего.', b)


# ---------------------------------------------------------------- 2.1
def bottleneck():
    b = title('2.1', ['Узкое место', 'переехало']) + key([('человек', HU), ('агент', AI)])
    top, h = 452, 690
    zones = [top + h * i / 3 for i in range(4)]
    mid = [(zones[i] + zones[i + 1]) / 2 for i in range(3)]
    wide, neck = 150, 17
    lx, rx = 470, 846

    def table(ws):
        """Полуширина трубы по высоте: (y, w)."""
        ys = [zones[0], mid[0], mid[1], mid[2], zones[3]]
        w = [ws[0], ws[0], ws[1], ws[2], ws[2]]
        out = []
        for i in range(1, 5):
            c = (ys[i] - ys[i - 1]) * 0.55
            for t in [j / 24 for j in range(24)]:
                u = 1 - t
                y = u**3 * ys[i-1] + 3*u*u*t * (ys[i-1] + c) + 3*u*t*t * (ys[i] - c) + t**3 * ys[i]
                x = u**3 * w[i-1] + 3*u*u*t * w[i-1] + 3*u*t*t * w[i] + t**3 * w[i]
                out.append((y, x))
        out.append((ys[4], w[4]))
        return out

    def hw(tab, y):
        if y <= tab[0][0]: return tab[0][1]
        for (y0, w0), (y1, w1) in zip(tab, tab[1:]):
            if y0 <= y <= y1: return w0 + (w1 - w0) * (y - y0) / max(y1 - y0, 1e-6)
        return tab[-1][1]

    def shape(cx, tab):
        return ('M' + ' L'.join(f'{cx - w:.1f},{y:.1f}' for y, w in tab) + ' L' +
                ' L'.join(f'{cx + w:.1f},{y:.1f}' for y, w in reversed(tab)) + 'Z')

    def pile(cx, tab, y_bottom, y_top, col, r=8.5, step=25):
        """Очередь задач: плотная укладка над узким местом."""
        s, row, y = '', 0, y_bottom
        while y > y_top:
            w = (min(hw(tab, y - r - 4), hw(tab, y), hw(tab, y + r + 4)) if tab else 40 + (y_bottom - y) * 1.0) - r - 7
            n = int(w // step)
            off = step / 2 if row % 2 else 0
            xs = [i * step + off for i in range(-n - 1, n + 1)]
            for x in xs:
                if abs(x) <= w: s += circ(cx + x, y, r, col)
            y -= step * .87; row += 1
        return s

    A, B = table([wide, neck, wide]), table([neck, wide, neck])
    for m, name in zip(mid, ['Постановка', 'Код', 'Проверка']):
        b += line(M, m + 26, W - M, m + 26, HAIR, 2)
        b += T(M, m + 10, name, 36, INK, 600)
    b += path(shape(lx, A), HU) + path(shape(rx, B), 'url(#g1)')
    b += pile(lx, A, mid[1] - 78, top + 20, WHITE)
    for y in (mid[1] - 48, mid[1] - 8, mid[1] + 34, mid[1] + 84): b += circ(lx, y, 8.5, WHITE)
    for x, y in ((-34, 150), (22, 186), (-70, 226), (64, 262), (-8, 288)): b += circ(lx + x, mid[1] + y, 8.5, WHITE)
    # очередь перед постановкой стоит снаружи, перед проверкой внутри
    b += pile(rx, None, top - 18, top - 96, CODE)
    for y in (top + 26, top + 74, top + 122): b += circ(rx, y, 8.5, WHITE)
    b += pile(rx, B, mid[2] - 74, mid[1] - 52, WHITE)
    for y in (mid[2] - 44, mid[2] + 6, mid[2] + 62): b += circ(rx, y, 8.5, WHITE)
    b += T(lx, top - 28, 'Было', 44, INK, 800, 'middle', 'Display')
    b += T(rx - 154, top - 28, 'Стало', 44, INK, 800, 'middle', 'Display')
    b += foot(['Раньше все ждали код. Теперь ждут того,', 'кто поставит задачу и проверит результат.'])
    save('2-1-bottleneck',
         'Две трубы с очередью задач. Раньше очередь стояла перед узким местом «код». Теперь код широкий, '
         'а очередь стоит перед постановкой задачи и перед проверкой.', b,
         defs=('<linearGradient id="g1" x1="0" y1="0" x2="0" y2="1">' + ''.join(f'<stop offset="{o}" stop-color="{c}"/>'
               for o, c in ((.2, HU), (.38, AI), (.62, AI), (.8, HU))) + '</linearGradient>'))


# ---------------------------------------------------------------- 3.4
def five_states():
    b = title('3.3', ['Один экран,', 'пять состояний']) + key([('действует человек', HU), ('работает ИИ', AI)])
    px, pw = M + 16, 560
    y0, sh, gap = 344, 174, 12
    lx = px + pw + 62
    names = ['Обычное', 'Загрузка', 'Пусто', 'Ошибка', 'Успех']
    asks = [['Что это', 'и что дальше?'], ['Сколько', 'ещё ждать?'], ['С чего', 'начать?'],
            ['Что сломалось,', 'как починить?'], ['Точно готово?', 'Можно вернуть?']]
    for i in range(5):
        y = y0 + i * (sh + gap); x = px + (-14 if i % 2 else 0)
        r = 62
        if i == 0:
            d = f'M{x},{y+sh} V{y+r} Q{x},{y} {x+r},{y} H{x+pw-r} Q{x+pw},{y} {x+pw},{y+r} V{y+sh}'
        elif i == 4:
            d = f'M{x},{y} V{y+sh-r} Q{x},{y+sh} {x+r},{y+sh} H{x+pw-r} Q{x+pw},{y+sh} {x+pw},{y+sh-r} V{y}'
        else:
            d = None
        if d:
            b += path(d, PANEL, INK, 7)
        else:
            b += rect(x, y, pw, sh, PANEL) + line(x, y, x, y + sh, INK, 7) + line(x + pw, y, x + pw, y + sh, INK, 7)
        ix, iw = x + 38, pw - 76
        if i == 0:
            b += line(x + pw / 2 - 44, y + 26, x + pw / 2 + 44, y + 26, INK, 9, CAP)
            b += T(ix, y + 92, 'Заявка № 1042', 38, INK, 600)
            b += T(ix, y + 144, 'ДТП, 7 документов', 34, INK2, 400)
            b += path(f'M{x+pw-66},{y+82} l22,22 l-22,22', 'none', HU, 9, CAP)
        if i == 1:
            b += T(ix, y + 72, 'Читаю документы: 3 из 7', 34, INK, 500)
            b += rect(ix, y + 106, iw, 14, HAIR, r=7) + rect(ix, y + 106, iw * 3 / 7, 14, AI, r=7)
        if i == 2:
            b += T(ix, y + 64, 'Новых заявок нет', 34, INK, 500)
            b += rect(ix, y + 90, 334, 60, HU, r=30) + T(ix + 167, y + 131, 'Подключить почту', 32, INK, 600, 'middle')
        if i == 3:
            b += T(ix, y + 64, 'Не открылся «полис.pdf»', 34, INK, 500)
            b += rect(ix, y + 90, 344, 60, HU, r=30) + T(ix + 172, y + 131, 'Загрузить ещё раз', 32, INK, 600, 'middle')
        if i == 4:
            b += T(ix, y + 62, 'Решение отправлено', 34, INK, 500)
            b += T(ix, y + 116, 'Вернуть', 34, INK, 600)
            b += line(ix, y + 125, ix + width('Вернуть', 34, 600), y + 127, HU, 5)
            b += path(f'M{x+pw-104},{y+76} l20,22 l38,-44', 'none', AI, 10, CAP)
        b += T(lx, y + 48, names[i], 38, INK, 800, fam='Display')
        b += T(lx, y + 96, asks[i], 34, INK2, 400, lh=1.24)
    b += T(M, H - 44, 'Агент обычно рисует только первое. Просите все пять.', 34, INK, 500)
    save('3-3-five-states',
         'Экран телефона, разрезанный на пять полос: обычное состояние, загрузка, пусто, ошибка и успех. Рядом вопрос человека, на который отвечает каждое.', b)


# ---------------------------------------------------------------- 3.4
def waiting():
    b = title('3.4', ['Чем дольше думает,', 'тем больше говорит']) + key([('говорит ИИ', AI), ('решает человек', HU)])
    y0, y1, x = 372, 1172, 230
    span = math.log10(600) + 1
    Y = lambda s: y0 + (math.log10(s) + 1) / span * (y1 - y0)          # логарифмическая линейка: от 0,1 с до 10 минут
    b += line(x, y0, x, y1, INK, 5, CAP)
    for s, name in ((.1, '0,1 с'), (1, '1 с'), (10, '10 с'), (60, '1 мин'), (600, '10 мин')):
        b += line(x - 20, Y(s), x + 20, Y(s), INK, 5, CAP) + T(x - 38, Y(s) + 11, name, 32, INK, 700, 'end', fam='Mono')
    for s in (.2, .3, .5, 2, 3, 5, 20, 30, 120, 180, 300):
        b += line(x - 9, Y(s), x + 9, Y(s), INK, 3, CAP)
    bx = 294; full = W - M - bx
    mid = lambda a, c: (Y(a) + Y(c)) / 2
    b += T(bx, mid(.1, 1) - 6, ['Ничего. Мелькнувший', 'кружок только мешает.'], 36, INK2, 400)
    m = mid(1, 10)
    b += rect(bx, m - 46, 452, 92, AI1, r=26) + T(bx + 32, m + 13, 'Читаю документы…', 38, INK, 600)
    m = mid(10, 60)
    b += rect(bx, m - 68, full, 136, AI2, r=30) + T(bx + 32, m - 12, 'Прочитано 3 из 7', 38, INK, 600)
    b += rect(bx + 32, m + 22, 400, 18, WHITE, r=9) + rect(bx + 32, m + 22, 400 * 3 / 7, 18, AI, r=9)
    b += rect(bx + full - 248, m - 34, 216, 68, HU, r=34) + T(bx + full - 140, m + 12, 'Прервать', 34, INK, 700, 'middle')
    m = mid(60, 600)
    b += rect(bx, m - 82, full, 164, AI, r=34) + T(bx + 36, m - 12, ['Закончу минут через пять.', 'Идите, я напишу.'], 42, WHITE, 700)
    b += foot(['До секунды молчим, после минуты отпускаем.'], y=1270)
    save('3-4-waiting',
         'Линейка времени от десятой доли секунды до десяти минут. До секунды не показываем ничего, от секунды пишем «читаю документы», '
         'от десяти секунд показываем три из семи и кнопку «прервать», от минуты отпускаем человека и обещаем написать.', b)


# ---------------------------------------------------------------- 4.9
def nets():
    b = title('4.9', ['Ошиблась десять раз,', 'клиент увидел один'], size=78) + key([('ИИ', AI), ('код', CODE), ('человек', HU)])
    x0, p, r = 446, 60, 21
    X = [x0 + i * p for i in range(10)]
    top, net = 372, 506
    rows = [(660, ['Повтор', 'с объяснением'], X[:6], AI, '6'), (800, ['Запасной путь', 'или шаблон'], X[6:8], CODE, '2'),
            (940, ['Человек'], X[8:9], HU, '1'), (1100, ['Клиент'], X[9:], INK, '1')]
    for y, _, _, _, _ in rows:
        b += line(M, y + 58, W - M, y + 58, HAIR, 2)
    for y, _, xs, c, _ in rows:
        for x in xs:
            b += line(x, top, x, y, c, 5)
    # сетка: девять ответов она цепляет, десятый проходит мимо
    b += line(X[0] - 34, net, X[8] + 30, net, CODE, 13, CAP)
    b += T(M, net - 8, ['Проверка формы', 'и правил'], 36, INK, 700, lh=1.2)
    b += T(M, top - 2, ['Плохие ответы'], 36, INK, 700)
    for x in X:
        b += circ(x, top - 12, r, AI)
    for y, lab, xs, c, n in rows:
        for x in xs:
            b += circ(x, y, r, c)
        b += T(M, y + (12 if len(lab) == 1 else -8), lab, 36, INK, 700 if c == INK else 500, lh=1.2)
    b += foot(['Десятый выглядел правильно, и система о нём', 'не знает. Поэтому журналы читают глазами.'], y=1238)
    save('4-9-nets',
         'Десять плохих ответов падают вниз. Проверка формы и правил поймала девять: шесть исправил повтор, два запасной путь, один человек. '
         'Десятый прошёл мимо сетки и дошёл до клиента.', b)


# ---------------------------------------------------------------- 4.10
def circuit():
    b = title('4.10', 'Промпт — не забор', WHITE, DK_INK2)
    L, Rr = 172, 908
    xs = [330, 540, 750]
    g = 46

    def one(top, h, open3, lamp):
        bot, s, prev = top + h, '', L
        for cx in xs:
            s += line(prev, top, cx - g, top, WHITE, 6, CAP)
            prev = cx + g
        s += line(prev, top, Rr, top, WHITE, 6, CAP)
        s += path(f'M{L},{top} V{bot} H{540-66}', 'none', WHITE, 6, CAP)
        s += path(f'M{Rr},{top} V{bot} H{540+66}', 'none', WHITE, 6, CAP)
        for k, cx in enumerate(xs):
            if k == 2 and open3:
                s += line(cx - g, top, cx + g - 14, top - 66, DK_HU, 13, CAP)
            else:
                s += line(cx - g, top, cx + g, top, WHITE, 11, CAP)
            s += circ(cx - g, top, 13, DK, WHITE, 6) + circ(cx + g, top, 13, DK, WHITE, 6)
        if lamp:
            s += circ(540, bot, 200, 'url(#glow)')
            for a in range(0, 360, 30):
                ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))
                if abs(sa) < .1: continue
                s += line(540 + 88 * ca, bot + 88 * sa, 540 + 118 * ca, bot + 118 * sa, AI3, 7, CAP)
            s += circ(540, bot, 70, DK_AI) + T(540, bot + 11, 'утечка', 33, WHITE, 700, 'middle')
        else:
            d = 66 * math.sqrt(.5)
            s += circ(540, bot, 66, DK, WHITE, 6)
            s += line(540 - d, bot - d, 540 + d, bot + d, WHITE, 6) + line(540 - d, bot + d, 540 + d, bot - d, WHITE, 6)
        return s

    ya, yb = 420, 870
    for cx, l in zip(xs, [['закрытые', 'данные'], ['чужой', 'текст'], ['выход', 'наружу']]):
        b += T(cx, ya - 84, l, 36, WHITE, 600, 'middle', lh=1.2)
    b += one(ya, 236, False, True)
    b += (f'<g transform="rotate(-5 {L} {ya+120})">' + rect(M - 6, ya + 62, 306, 122, WHITE) +
          T(M + 24, ya + 113, ['«Пожалуйста,', 'не выдавай»'], 36, INK, 500, lh=1.2) + '</g>')
    b += T(xs[2] + 8, yb - 92, 'разомкнули', 36, WHITE, 700, 'middle')
    b += one(yb, 236, True, False)
    b += foot(['Просьба в промпте цепь не разрывает.', 'Уберите одно из трёх, и ток не пойдёт.'], WHITE)
    save('4-10-circuit',
         'Электрическая цепь с тремя выключателями: закрытые данные, чужой текст, выход наружу. Пока все замкнуты, лампа «утечка» горит, '
         'и записка с просьбой ничего не меняет. Стоит разомкнуть один, и лампа гаснет.', b, DK,
         f'<radialGradient id="glow"><stop offset="0" stop-color="{DK_AI}" stop-opacity=".75"/><stop offset="1" stop-color="{DK_AI}" stop-opacity="0"/></radialGradient>')


# ---------------------------------------------------------------- 4.6
def roundabout():
    b = title('4.6', ['Самое важное', 'в цикле — выходы']) + key([('человек', HU), ('агент', AI), ('код', CODE)])
    cx, cy, R, w = 372, 770, 214, 80
    P = lambda a: (cx + R * math.cos(math.radians(a)), cy + R * math.sin(math.radians(a)))
    road = lambda d, col: path(d, 'none', col, w)
    ex, ey = P(-38); gx, gy = P(50); hx, hy = P(140)
    y1, y2, y3 = 500, 770, 1052
    d0 = f'M-20,{y3} H70 C150,{y3} 150,{hy+60:.0f} {hx:.0f},{hy:.0f}'
    d1 = f'M{ex:.0f},{ey:.0f} C{ex+64:.0f},{ey-66:.0f} {ex+76:.0f},{y1} {ex+190:.0f},{y1} H{W+20}'
    d2 = f'M{cx+R},{y2} H{W+20}'
    d3 = f'M{gx:.0f},{gy:.0f} C{gx+58:.0f},{gy+66:.0f} {gx+90:.0f},{y3} {gx+200:.0f},{y3} H{W+20}'
    b += road(d0, HU) + road(d3, HU) + road(d2, CODE) + road(d1, AI)
    b += circ(cx, cy, R, 'none', AI, w)
    dash = ' stroke-dasharray="20 19"'
    for d in (d0.replace('M-20', 'M96').replace(' H70', ' H96'), d1.replace(f'H{W+20}', 'H900'), d2.replace(f'H{W+20}', 'H900'), d3.replace(f'H{W+20}', 'H900')):
        b += path(d, 'none', WHITE, 5, dash)
    b += circ(cx, cy, R, 'none', WHITE, 5, dash)
    for x, y in ((60, y3), (958, y1), (958, y2), (958, y3)):
        b += path(f'M{x-12},{y-19} l22,19 l-22,19', 'none', WHITE, 9, CAP)
    for i, l in enumerate(['решает', 'делает', 'смотрит', 'проверяет']):
        b += T(cx, cy - 74 + i * 58, l, 38, INK, 600, 'middle')
    b += T(M, y3 + 84, 'цель', 38, INK, 700)
    b += T(W - M, y1 - 62, 'готово', 38, INK, 700, 'end')
    b += T(W - M, y2 - 62, 'кончился бюджет', 38, INK, 700, 'end')
    b += T(W - M, y3 - 62, 'нужен человек', 38, INK, 700, 'end')
    b += foot(['Агент без выходов ездит по кругу, пока не кончатся', 'деньги. Сначала пишем выходы, потом цикл.'], size=36)
    save('4-6-roundabout',
         'Круговой перекрёсток: агент решает, делает, смотрит, проверяет и едет дальше по кругу. Три съезда: готово, кончился бюджет, нужен человек.', b)


# ---------------------------------------------------------------- 5.7
def facade():
    b = title('5.7', ['Зелёные тесты', 'тоже врут']) + key([('хитрит агент', AI), ('проверяет человек', HU)])
    ground = 1000
    fx, fy, fw = M, 470, 430
    fh = ground - fy
    b += path(f'M{fx},{ground} V{fy} L{fx+fw/2},{fy-96} L{fx+fw},{fy} V{ground} Z', AI)
    cols, rows, cw, ch = 3, 4, 86, 92
    gxs = (fw - cols * cw) / (cols + 1); gys = (fh - rows * ch) / (rows + 1)
    for r in range(rows):
        for c in range(cols):
            x = fx + gxs + c * (cw + gxs); y = fy + gys + r * (ch + gys)
            b += rect(x, y, cw, ch, WHITE)
            b += path(f'M{x+24},{y+48} l16,18 l26,-36', 'none', AI, 10, CAP)
    b += path(f'M{fx+fw},{ground} V{fy} l22,-14 V{ground-14} Z', AI_D)
    b += path(f'M{fx+fw/2},{fy-96} l22,-14 L{fx+fw+22},{fy-14} L{fx+fw},{fy} Z', AI_D)
    ex = fx + fw + 20
    for y, x in ((fy + 60, ex + 300), (fy + 236, ex + 200), (fy + 398, ex + 104)):
        b += line(ex, y, x, ground, INK, 12, CAP)
    b += line(M - 22, ground, W - M + 22, ground, INK, 6)
    for n, x, y, l in (('1', ex + 92, fy + 66, ['ответ вписан', 'под пример']), ('2', ex + 186, fy + 236, ['проверку', 'ослабили']),
                       ('3', ex + 276, fy + 404, ['тест', 'удалили'])):
        b += badge(x + 8, y - 12, n, AI, WHITE) + T(x + 48, y, l, 36, INK, 600, lh=1.2)
    b += T(M, 1080, 'Чем выбить подпорку', 38, INK, 800, fam='Display')
    for i, s_ in enumerate(['Часть проверок агент не видит.', 'Ломаем код нарочно: тест обязан упасть.',
                            'Тесты меняет только человек.']):
        b += badge(M + 25, 1132 + i * 62, str(i + 1), HU, INK) + T(M + 72, 1144 + i * 62, s_, 36, INK, 500)
    save('5-7-facade',
         'Театральный фасад с двенадцатью окнами-галочками стоит на трёх подпорках: ответ вписан под пример, проверку ослабили, тест удалили. '
         'Ниже три способа выбить подпорку.', b)


# ---------------------------------------------------------------- 5.9
def diff():
    b = title('5.9', ['Куда смотреть', 'в коде агента']) + key([('написал агент', AI), ('спрашиваете вы', HU)])
    mono = CSS['Mono']
    files = [
        ('test_claim.py', '-', 'assert total == 4820', 'Исчезла проверка', 'Кто разрешил её убрать?', (260, 330)),
        ('access.json', '+', '"role": "admin"', 'Стало больше прав', 'Зачем задаче admin?', (300, 210)),
        ('requirements.txt', '+', 'pdf-claims-reader', 'Новая библиотека', 'Она вообще существует?', (200, 280)),
        ('0042_clean.sql', '+', 'DROP COLUMN phone', 'Тронуты данные', 'Как вернём назад?', (340, 240)),
        ('billing.py', '+', 'def refund(claim):', 'Чужой файл', 'Этого в задаче не было.', (220, 320)),
    ]
    x, w, y, h, gap = M, 446, 344, 158, 14
    for i, (f, sign, code, name, ask, (a, c)) in enumerate(files):
        yy = y + i * (h + gap)
        b += rect(x, yy, w, h, PANEL, r=10)
        b += f'<text x="{x+22}" y="{yy+38}" font-family="{mono}" font-size="25" font-weight="500" fill="{INK2}">{f}</text>'
        b += rect(x + 22, yy + 58, a, 10, HAIR)
        col = CODE if sign == '-' else AI
        b += rect(x, yy + 82, w, 46, col)
        t = '\u2212 ' if sign == '-' else '+ '
        code_ = esc(t + code)
        USED.setdefault(('Mono', 500), set()).update(f + code_)
        b += (f'<text x="{x+22}" y="{yy+115}" font-family="{mono}" font-size="29" font-weight="500" fill="{WHITE}">{code_}</text>')
        b += rect(x + 22, yy + 141, c, 8, HAIR)
        lx = x + w + 40
        b += line(x + w, yy + 105, lx, yy + 105, HU, 5) + badge(lx + 12, yy + 105, '?', HU, INK, 27, 34)
        b += T(lx + 56, yy + 84, name, 36, INK, 800, fam='Display')
        b += T(lx + 56, yy + 130, ask, 30, INK2, 400)
    b += T(M, H - 52, 'Сначала эти пять мест, потом строки по порядку.', 36, INK, 500)
    save('5-9-diff',
         'Пять кусков изменённого кода с выделенной строкой и вопросом к каждой: исчезла проверка, стало больше прав, новая библиотека, тронуты данные, чужой файл.', b)


# ---------------------------------------------------------------- 6.4
def circles():
    b = title('6.4', ['Расширяем круг,', 'пока всё тихо']) + key([('видят люди', HU), ('выключатель', CODE)])
    cx, base, R = 408, 1112, 336
    steps = [(1, HU1, '100 %'), (.25, HU2, '25 %'), (.05, HU3, '5 %'), (.0024, HU, '1 клиент')]
    for share, col, *_ in steps:                       # площадь круга равна доле людей
        q = R * math.sqrt(share)
        b += circ(cx, base - q, q, col)
    for share, col, name in steps:
        y = base - 2 * R * math.sqrt(share)
        b += line(cx, y, 772, y, INK, 2, ' stroke-dasharray="2 9" stroke-linecap="round"')
        b += T(792, y + 16, name, 46, INK, 800, fam='Display')
    # выключатель: один щелчок назад
    b += rect(M, 1066, 118, 62, CODE, r=31) + circ(M + 31, 1097, 23, WHITE)
    b += T(M, 1036, 'выкл', 30, INK2, 700, fam='Mono')
    b += foot(['Площадь круга — доля людей.', 'Стало хуже — щёлкнули обратно.'], y=1224)
    save('6-4-circles',
         'Вложенные круги, площадь равна доле людей: один клиент, пять процентов, четверть, все. Рядом выключатель, который возвращает старую версию.', b)


# ---------------------------------------------------------------- 6.5
def trace():
    b = title('6.6', ['Один запрос —', 'один след']) + key([('код', CODE), ('модель', AI)])
    x0, x1 = M, W - M
    total = 3.2
    sx = lambda t: x0 + (x1 - x0) * t / total
    rows = [
        (0.0, 0.1, 'Пришла заявка', '', CODE),
        (0.1, 0.5, 'Нашли документы 44 и 12', '', CODE),
        (0.5, 0.9, 'Взяли данные клиента', '', CODE),
        (0.9, 2.6, 'Модель написала ответ', 'промпт 4.1.2 · 4 120 токенов · $0,02', AI),
        (2.6, 2.7, 'Формат не прошёл проверку', '', INK),
        (2.7, 3.2, 'Отдали запасной ответ', '', CODE),
    ]
    y, bh, ys = 378, 32, []
    for r in rows:
        ys.append(y); y += 170 if r[3] else 116
    end = y - 6
    for t in (0, 1, 2, 3):
        b += line(sx(t), 340, sx(t), end, HAIR, 2)
        b += T(sx(t), end + 42, f'{t} с' if t else '0', 32, INK2, 400, 'start' if t == 0 else 'middle')
    for i, (a, z, name, sub, col) in enumerate(rows):
        yy = ys[i]
        xa, xz = sx(a), sx(z)
        if i < 5:
            b += line(xz, yy + 22 + bh, xz, ys[i + 1] + 22, MUTED, 4, ' stroke-dasharray="1 11" stroke-linecap="round"')
        b += rect(xa, yy + 22, xz - xa, bh, col)
        if a > 2:
            b += T(xz, yy + 6, name, 36, INK, 700, 'end', extra=HALO)
        else:
            b += T(xa, yy + 6, name, 36, INK, 600, extra=HALO)
        if sub:
            b += T(xa, yy + 98, sub, 32, INK2, 400, extra=HALO)
    b += foot(['Сервер ответил «всё хорошо» за 3,2 секунды.', 'Только след показал: клиент получил заглушку.'])
    save('6-6-trace',
         'Водопад одного запроса длиной 3,2 секунды: поиск документов, данные клиента, ответ модели, проваленная проверка формата и запасной ответ.', b)


# ---------------------------------------------------------------- 7.4
def dots():
    b = title('7.3', ['Где теряются люди'])
    n = 100
    size = W - 2 * M
    p = size / n
    y0 = 262
    def rows(first, last, col, r):
        """Строка из ста точек — это пунктир с круглыми концами: вектор и мало места."""
        d = ''.join(f'M{M + p / 2:.2f} {y0 + p * (i + .5):.2f}h{p * (n - 1) + .01:.2f}' for i in range(first, last))
        return f'<path d="{d}" fill="none" stroke="{col}" stroke-width="{2 * r}" stroke-linecap="round" stroke-dasharray="0 {p}"/>'
    b += rows(0, 88, HU3, 2.6) + rows(88, 99, HU, 4.1) + rows(99, 100, INK, 4.5)
    def tag(yrow, num, txt, col):
        wn = width(num, 88, 900, 'Display') - 3 * len(num) + 12; wt = width(txt, 36, 500)
        cols = math.ceil((wn + wt + 70) / p)
        y = y0 + yrow * p
        return rect(M - 2, y, cols * p + 2, 11 * p, WHITE) + T(M, y + 80, num, 88, col, 900, fam='Display', extra=' letter-spacing="-3" word-spacing="12"') + T(M + wn + 28, y + 76, txt, 36, col, 500)
    b += tag(3, '10 000', 'пришли', INK)
    b += tag(76, '1 200', 'сделали главное действие', INK)
    yb = y0 + size
    b += T(M, yb + 84, '100', 88, INK, 900, fam='Display', extra=' letter-spacing="-3"')
    b += T(M + width('100', 88, 900, 'Display') + 18, yb + 80, 'заплатили: одна строка из ста', 36, INK, 600)
    save('7-3-dots',
         'Десять тысяч точек, сто строк по сто: восемьдесят восемь строк ушли без действия, двенадцать сделали главное действие, одна строка заплатила.', b)


# ---------------------------------------------------------------- 7.5
def tally():
    b = title('7.5', ['Чините самую', 'длинную строку']) + key([('считает человек', HU)])
    rows = [(['Не заметила', 'вторую страницу'], 11), (['Перепутала', 'две даты'], 4), (['Взяла', 'чужой номер'], 3),
            (['Оборвала', 'список'], 1), (['Ответила', 'не тем тоном'], 1)]
    y, x0 = 372, 470
    for i, (lab, n) in enumerate(rows):
        h = 190 if i == 0 else 146
        cy = y + h / 2
        if i == 0:
            b += rect(0, y, W, h, HU1)
        elif i > 1:
            b += line(M, y, W - M, y, HAIR, 2)
        b += T(M, cy - 8, lab, 38 if i == 0 else 34, INK, 700 if i == 0 else 500, lh=1.2)
        s, c, w = (58, HU, 13) if i == 0 else (40, HU, 9)
        x = x0
        for k in range(n):
            if k % 5 == 4:                      # пятая палочка перечёркивает четыре
                b += line(x - 4 * s * .5 - s * .28, cy + s * .55, x - s * .2, cy - s * .62, c, w, CAP)
                x += s * .62
                continue
            lean = (3, -2, 4, 0, -3)[(k * 2 + i) % 5]
            b += line(x + lean, cy - s, x, cy + s, c, w, CAP)
            x += s * .5
        b += T(W - M, cy + (30 if i == 0 else 18), str(n), 88 if i == 0 else 50, INK, 900 if i == 0 else 700, 'end', fam='Display')
        y += h
    b += foot(['Прочитали 50 ответов, нашли 20 промахов.', 'Одна починка закроет больше половины.'], y=1240)
    save('7-5-tally',
         'Листок с палочками: из двадцати промахов модели одиннадцать раз не замечена вторая страница, четыре раза перепутаны даты, '
         'три раза взят чужой номер, по одному разу оборван список и выбран не тот тон.', b)


# ---------------------------------------------------------------- 8.3
def receipt():
    b = title('8.2', ['Самая дорогая', 'строка — человек'], WHITE, DK_INK2)
    x, y, w, h = 170, 340, 740, 862
    z = 20
    n = int(w / (2 * z))
    d = f'M{x},{y+z} '
    for i in range(n):
        d += f'l{w/n/2:.2f},{-z} l{w/n/2:.2f},{z} '
    d += f'V{y+h-z} '
    for i in range(n):
        d += f'l{-w/n/2:.2f},{z} l{-w/n/2:.2f},{-z} '
    b += path(d + 'Z', WHITE)
    ix, ir = x + 52, x + w - 52
    b += T(ix, y + 84, 'Разбор одной заявки', 38, INK, 600)
    items = [('Проверка человеком', 20), ('Модель', 12), ('Инструменты', 5), ('Поддержка', 5), ('Поиск по документам', 3), ('Наблюдение', 2)]
    assert sum(v for _, v in items) == 47
    # человеку уходит 12 заявок из 100 (доля из дашборда автора), 5 минут по $20 в час
    assert abs(5 / 60 * 20 * 0.12 - 0.20) < 1e-9
    yy = y + 158
    full = ir - ix
    tn = ' style="font-variant-numeric:tabular-nums"'
    for i, (n_, v) in enumerate(items):
        c = {0: HU, 1: AI}.get(i, CODE)
        b += T(ix, yy, n_, 36, INK, 700 if i == 0 else 400)
        b += T(ir, yy, f'$0,{v:02d}', 36, INK, 700 if i == 0 else 500, 'end', extra=tn)
        b += rect(ix, yy + 15, full * v / 20, 10, c, r=2)
        if i == 0:
            b += T(ix, yy + 60, '12 заявок из 100, по 5 минут', 32, INK2, 400)
            yy += 42
        yy += 74
    b += line(ix, yy - 18, ir, yy - 18, INK, 3, ' stroke-dasharray="1 11" stroke-linecap="round"')
    b += T(ix, yy + 40, 'Себестоимость', 38, INK, 600) + T(ir, yy + 40, '$0,47', 38, INK, 600, 'end', extra=tn)
    b += T(ix, yy + 92, 'Цена для клиента', 38, INK, 400) + T(ir, yy + 92, '$1,00', 38, INK, 400, 'end', extra=tn)
    b += T(ix, yy + 144, 'Остаётся', 38, INK, 600) + T(ir, yy + 144, '$0,53', 38, INK, 600, 'end', extra=tn)
    b += foot(['Модель вдвое дешевле: минус 6 центов.', 'Человеку 6 заявок вместо 12: минус 10.'], WHITE, y=1254, size=38)
    save('8-2-receipt',
         'Чек за разбор одной заявки: проверка человеком 12 заявок из 100 даёт 20 центов на каждую, модель 12, инструменты 5, поддержка 5, поиск 3, наблюдение 2. Себестоимость 47 центов при цене доллар.', b, DK)


# ---------------------------------------------------------------- 8.6
def payback():
    b = title('8.6', ['Не два месяца,', 'а три с третью'])
    x0, dx = 150, 138
    X = lambda m: x0 + m * dx
    Y = lambda v: 700 - v * 1.02                                   # доллары
    b += path(f'M{X(0)},{Y(0)} V{Y(-300):.1f} L{X(300/90):.1f},{Y(0)} Z', HU2)
    b += line(X(0), Y(-300), X(3.6), Y(240), MUTED, 5, ' stroke-dasharray="4 14" stroke-linecap="round"')
    b += line(X(0), Y(0), W - M, Y(0), INK, 3)
    for m in range(1, 7):
        b += line(X(m), Y(0) - 8, X(m), Y(0) + 8, INK, 3)
        if m != 2:                                                 # у двойки своя подпись
            b += T(X(m), Y(0) - 20, str(m), 32, INK2, 500, 'middle', fam='Mono')
    b += T(W - M, Y(0) + 50, 'месяцы', 32, INK2, 400, 'end')
    b += line(X(0), Y(-300), X(6), Y(240), INK, 9, CAP)
    b += circ(X(0), Y(-300), 15, INK) + T(X(0) + 34, Y(-300) + 26, '−$300', 46, INK, 800, fam='Display') + T(X(0) + 206, Y(-300) + 25, 'привели клиента', 36, INK, 500)
    b += circ(X(2), Y(0), 15, WHITE, MUTED, 6)
    b += T(X(1.72), Y(0) - 108, ['если забыть', 'про расходы'], 32, INK2, 400, 'end', lh=1.2)
    b += T(X(2) - 40, Y(0) - 22, '2', 52, INK2, 800, 'end', fam='Display')
    b += circ(X(300 / 90), Y(0), 20, HU, INK, 6) + T(X(300 / 90) + 2, Y(0) + 118, '3,3', 104, INK, 900, fam='Display')
    b += T(X(6), Y(240) - 34, '+$240', 46, INK, 800, 'end', fam='Display') + T(X(6), Y(240) - 86, 'за полгода', 34, INK, 500, 'end')
    b += foot(['Платит 150 в месяц, 60 съедают модель', 'и поддержка: 300 ÷ 90 = 3,3 месяца.'], y=1212)
    save('8-6-payback',
         'Линия денег одного клиента: в начале минус триста долларов, каждый месяц возвращается девяносто, ноль пройден через три с третью месяца. '
         'Пунктиром то же без учёта расходов: два месяца.', b)


if __name__ == '__main__':
    only = sys.argv[3:]
    for f in (phrasebook, cheapest_test, bottleneck, five_states, waiting, roundabout, nets, circuit, facade, diff, circles, trace, dots, tally, receipt, payback):
        if not only or f.__name__ in only:
            f()
