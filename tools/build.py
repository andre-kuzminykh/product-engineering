# -*- coding: utf-8 -*-
"""Собирает page/index.html и plan.md, пересчитывает число слов и время в voiceover/.
Источники: data.py (темы), meta.py (программы, проверка, исправления), voice_sources.py, voiceover/m*.md.
Сначала нужны рисунки: python3 tools/draw.py build/svg <папка шрифтов серии>"""
import glob, html, json, os, re, sys
sys.path.insert(0, os.path.dirname(__file__))
from data import M, BOOK, SUB, SERIES
import meta as X
from voice_sources import S
import voice
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = lambda s: html.escape(s, quote=True)
up = lambda s: s[:1].upper() + s[1:]
nb = lambda s: re.sub(r'(?<=\d)[  ](?=\d{3}\b)|(?<=\d) (?=%)', '\u00a0', s)
typo = lambda s: re.sub(r'(?<![\w-])([А-Яа-яA-Za-z]{1,2}) ', '\\1\u00a0', nb(s)).replace(' —', '\u00a0—')

VO = voice.load()
words = lambda k: voice.words(VO[k])
clock = lambda k: voice.clock(VO[k])
def plural(n, one, few, many):
    return one if n % 10 == 1 and n % 100 != 11 else few if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else many

def figs():
    d = {}
    for f in sorted(os.listdir(f'{ROOT}/build/svg'), key=lambda f: [int(x) if x.isdigit() else 0 for x in f.split('-')[:2]]):
        if f.endswith('.svg'):
            d.setdefault(int(f.split('-')[0]), []).append(f[:-4])
    return d
FIG = figs()

def svg_inline(n):
    s = open(f'{ROOT}/build/svg/{n}.svg', encoding='utf-8').read()
    s = re.sub(r'<title>.*?</title>', '', s, flags=re.S)
    s = re.sub(r'(<svg[^>]*?) width="\d+" height="\d+"', r'\1', s, count=1)
    ids = re.findall(r'id="([^"]+)"', s)
    for i in ids:
        s = s.replace(f'id="{i}"', f'id="{n}-{i}"').replace(f'url(#{i})', f'url(#{n}-{i})').replace(f'href="#{i}"', f'href="#{n}-{i}"')
    return s

def page():
    p = open(f'{ROOT}/tools/page.html', encoding='utf-8').read()
    tids = {}
    mods = []
    for i, m in enumerate(M, 1):
        li = []
        for j, (name, about, pic, _) in enumerate(m['t'], 1):
            tids[f'{i}.{j}'] = name
            li.append(f'<li id="t{i}-{j}"><span class="num">{i}.{j}</span><div><h3>{E(typo(name))}</h3><p>{E(typo(about))}</p>'
                      f'<p class="pic">Рисунок: {E(typo(pic))}</p>'
                      f'<details><summary>Озвучка <span>{words(f"{i}.{j}")} {plural(words(f"{i}.{j}"), "слово", "слова", "слов")}, {clock(f"{i}.{j}")}</span></summary><div class="vo"><div>'
                      + ''.join(f'<p>{E(typo(q))}</p>' for q in VO[f"{i}.{j}"]) + '</div><button type="button" class="cp">Скопировать текст</button></div></details></div></li>')
        ff = FIG.get(i, [])
        plates = ''.join(f'<figure class="plate">{svg_inline(n)}<figcaption>{E(typo(X.CAP[n]))}</figcaption></figure>' for n in ff)
        cls = 'plates one' if len(ff) == 1 else 'plates'
        mods.append(f'<section class="band mod" id="m{i}"><div class="in"><div class="{cls}">{plates}</div><header>'
                    f'<p class="mono">Модуль {i}</p><h2>{E(typo(m["name"]))}</h2><dl class="meta">'
                    f'<div><dt>Вместо кого</dt><dd>{E(typo(m["role"]))}</dd></div>'
                    f'<div><dt>Вопрос</dt><dd>{E(typo(m["q"]))}</dd></div><div><dt>На выходе</dt><dd>{E(typo(m["out"]))}</dd></div>'
                    f'<div><dt>Задание</dt><dd>{E(typo(m["task"]))}</dd></div><div><dt>Принято, если</dt><dd>{E(typo(m["ok"]))}</dd></div></dl></header>'
                    f'<ol class="t">{"".join(li)}</ol></div></section>')
    page_link = lambda t: f'<a href="#t{t.replace(".", "-")}">{t}</a>'
    idx = ''.join(f'<li>{E(a)} <span>{", ".join(page_link(t) for t in b.split())}</span></li>' for a, b in sorted(X.INDEX, key=lambda q: (q[0][0].isascii(), q[0].lower())))
    strip = '<span class="sp"><i class="s"></i><i class="x"></i></span>' + '<span class="sp"><i class="d"></i><i class="x"></i></span>' * 10 + '<span class="sp"><i class="h"></i><i class="h"></i></span>'
    assert strip.count('<i') == 24
    mins = round(sum(words(k) for k in VO) / 120)
    drawn = len(glob.glob(f'{ROOT}/infographics/*.svg'))
    facts = [('8', 'модулей'), ('80', 'тем'), (str(mins), plural(mins, 'минута', 'минуты', 'минут') + ' озвучки'), (str(drawn), plural(drawn, 'рисунок', 'рисунка', 'рисунков') + ' из 80')]
    rep = {
      'SEARCH': E('План книги «ИИ-разработка продуктов» и тексты озвучки к восьмидесяти коротким роликам: 8 модулей по 10 тем, от поиска идеи до экономики продукта. У каждой темы есть название, суть, свой рисунок и готовый текст ведущего. На карте можно выбрать программу для университета, компании или команды. Оглавление, учебный план, программа курса, сценарии рилсов, агентная разработка.'),
      'LEAD': E(typo('План книги и роликов, от первой идеи до экономики продукта. Одна тема — это разворот книги, свой рисунок и готовый текст озвучки.')),
      'FACTS': ''.join(f'<li><b>{a}</b>{E(b)}</li>' for a, b in facts),
      'NAV': '<a href="#map-sec">Карта</a>' + ''.join(f'<a href="#m{i}">{i}. {E(m["short"])}</a>' for i, m in enumerate(M, 1)) + ''.join(f'<a href="#{a}">{b}</a>' for a, b in [('format', 'Формат'), ('index', 'Указатель'), ('review', 'Проверка')]),
      'MODULES': '\n'.join(mods),
      'FORMATLEAD': E(typo('Как в первой книге серии: чёрное открытие с введением, десять разворотов с темами и разворот итогов. На развороте темы свой большой рисунок и одна-две схемы поменьше. Восемь модулей — это 192 страницы, со вступлением и приложениями выйдет около 230.')),
      'STRIP': strip,
      'INTRO': ''.join(f'<li><b>{E(a)}.</b> {E(typo(b))}</li>' for a, b in X.INTRO),
      'INDEX': idx,
      'REVIEWLEAD': E(typo(X.REVIEW_LEAD)),
      'REVIEWVOICE': E(typo(X.REVIEW_VOICE)),
      'REVIEW': ''.join(f'<div><h3>{E(a)}</h3><ul>{"".join(f"<li>{E(typo(t))}</li>" for t in b)}</ul></div>' for a, b in X.REVIEW),
      'FIXES': ''.join(f'<li><b>{E(a)}.</b> {E(typo(b))}' + (f' <a href="{E(u)}">Источник</a>' if u else '') + '</li>' for a, b, u in X.FIXES),
      'SOURCES': ''.join(f'<li><a href="{E(u)}">{E(a)}</a></li>' for a, u in X.SOURCES),
      'DATA': json.dumps(dict(routes=[dict(name=n, ids=i, about=a, line=l) for n, i, a, l in X.ROUTES], mods=[m['short'] for m in M], t=tids), ensure_ascii=False).replace('</', '<\\/'),
    }
    for k, v in rep.items():
        assert f'@@{k}@@' in p, k
        p = p.replace(f'@@{k}@@', v)
    assert '@@' not in p, re.findall(r'@@\w+@@', p)
    open(f'{ROOT}/page/index.html', 'w', encoding='utf-8').write(p)
    print('index.html', len(p.encode()) // 1024, 'КБ')

def plan():
    o = []
    w = o.append
    w(f'# {BOOK}: план книги и роликов\n')
    w(f'*{SUB}* {SERIES}.\n')
    w('8 модулей по 10 тем. Одна тема — один разворот книги со своим рисунком и один ролик до двух минут. Тексты озвучки лежат в папке [voiceover](voiceover/).\n')
    w('Сквозной пример про страховые заявки и состав программ предложены в этом плане, их можно поменять.\n')
    w('**Содержание:** ' + ' · '.join([f'[{i}. {m["name"]}](#m{i})' for i, m in enumerate(M, 1)] + ['[Формат](#format)', '[Программы](#programs)', '[Указатель](#index)', '[Проверка](#review)', '[Исправления](#fixes)', '[Источники](#sources)']) + '\n')
    for i, m in enumerate(M, 1):
        w(f'<a id="m{i}"></a>\n\n## {i}. {m["name"]}\n')
        w(f'**Вместо кого:** {m["role"]}  \n**Вопрос:** {m["q"]}  \n**На выходе:** {m["out"]}  \n**Задание:** {m["task"]}  \n**Принято, если:** {m["ok"]}\n')
        for j, (name, about, pic, take) in enumerate(m['t'], 1):
            n = next((f for f in FIG.get(i, []) if f.startswith(f'{i}-{j}-')), None)
            pic_ = f'[{pic}](infographics/{n}.png), нарисован' if n else pic
            w(f'**{i}.{j}. {name}**  \n{about}  \n*Рисунок:* {pic_}.  \n*Из лекций:* {take}.  \n[Озвучка, {clock(f"{i}.{j}")}](voiceover/m{i}.md#t{i}-{j})\n')
    w('<a id="format"></a>\n\n## Формат\n')
    w('**Модуль, 24 страницы, как в первой книге серии:** чёрное открытие и введение (разворот), десять разворотов с темами, итоги (разворот: главное, вопросы, практическое задание, чек-лист). Чётное число страниц нужно, чтобы развороты не съезжали. Восемь модулей — 192 страницы, со вступлением и приложениями около 230.\n')
    w('**Вступление, около 12 страниц, вне восьмидесяти тем:**\n')
    for a, b in X.INTRO: w(f'- **{a}.** {b}')
    w('\n**Приложения:** шаблоны файлов, словарь, промпты по стадиям, 50 учебных заявок. Команды, цены и имена моделей живут в онлайн-приложении, потому что быстро устаревают.\n')
    w('**Рисунки:** палитра «Библиотеки Датаиста», цвет несёт смысл: оранжевый — люди, фиолетовый — ИИ, серый — код и системы. Холст 1080×1350, он подходит для страницы, телефона и вертикального ролика. Заголовок рисунка — это вывод. Одна мысль на рисунок, формы не повторяются. На развороте рядом со своим рисунком стоят одна-две схемы из библиотеки серии.\n')
    w('**Тема не готова, пока в тексте нет ответа на вопрос студента:**\n')
    for a, b in X.MUST: w(f'- {a}: {b}')
    w('\n<a id="programs"></a>\n\n## Программы и сквозные линии\n')
    for n, ids, a, _ in X.ROUTES:
        w(f'- **{n}.** {a}' + ('' if len(ids) == 80 else ' Темы: ' + ', '.join(ids) + '.'))
    w('\n<a id="index"></a>\n\n## Указатель: где что искать\n')
    w(' · '.join(f'{a}: {b.replace(" ", ", ")}' for a, b in sorted(X.INDEX, key=lambda q: (q[0][0].isascii(), q[0].lower()))) + '\n')
    w('<a id="review"></a>\n\n## Кто это проверял\n')
    w(X.REVIEW_LEAD + '\n')
    for a, b in X.REVIEW:
        w(f'**{a}**\n'); [w(f'- {t}') for t in b]; w('')
    w(X.REVIEW_VOICE + '\n')
    w('<a id="fixes"></a>\n\n## Что исправлено в лекциях\n')
    for a, b, u in X.FIXES: w(f'- **{a}.** {b}' + (f' [Источник]({u})' if u else ''))
    w('\nМелочи:\n')
    for t in X.FIXES_SMALL: w(f'- {t}')
    w('\n<a id="sources"></a>\n\n## Источники\n')
    for a, u in X.SOURCES: w(f'- [{a}]({u})')
    open(f'{ROOT}/plan.md', 'w', encoding='utf-8').write('\n'.join(o) + '\n')
    print('plan.md', len('\n'.join(o).encode()) // 1024, 'КБ')

def voiceover():
    """Озвучка по модулям и паспорт с источниками: отдельно от произносимого текста."""
    TYPES = {'Концептуальный', 'Практический', 'Аналитический', 'Исторический', 'Сравнительный', 'Стратегический', 'Исследовательский', 'Философский', 'Теоретический', 'Разбор распространённого заблуждения'}
    src = ['# Источники и проверка\n',
           'Паспорт каждого ролика: тип, что зритель сможет сделать, чем подтверждены факты и что в тексте условно. Этот файл не читают вслух.\n',
           'Длина посчитана по 120 словам в минуту, без пауз. Когда появятся первые записи, скорость стоит поправить.\n']
    for i, m in enumerate(M, 1):
        o = [f'# Модуль {i}. {m["name"]}: озвучка\n']
        src.append(f'## Модуль {i}. {m["name"]}\n')
        for j, (name, *_) in enumerate(m['t'], 1):
            k = f'{i}.{j}'
            o.append(f'<a id="t{i}-{j}"></a>\n\n## {k}. {name}\n\nСлов: {words(k)} · Время: {clock(k)}\n')
            o += [q + '\n' for q in VO[k]]
            typ, goal, facts, note = S[k]
            assert typ in TYPES, typ
            src.append(f'**{k}. {name}**  \n{typ}. Зритель сможет {goal}.')
            src += [f'- {a}: <{u}>' for a, u in facts]
            if note: src.append(f'- Условно или с оговоркой: {note}')
            src.append('')
        open(f'{ROOT}/voiceover/m{i}.md', 'w', encoding='utf-8').write('\n'.join(o))
    open(f'{ROOT}/voiceover/sources.md', 'w', encoding='utf-8').write('\n'.join(src))
    print('voiceover', len(VO), 'текстов,', sum(words(k) for k in VO), 'слов')

page(); plan(); voiceover()
