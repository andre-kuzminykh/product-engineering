# -*- coding: utf-8 -*-
"""Озвучка из voiceover/m1.md … m8.md: номер темы → абзацы, число слов, время."""
import os, re

DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'voiceover')
PER_MIN = 120          # слов в минуту
LIMIT = 180            # секунд на ролик
WORD = re.compile(r"[0-9A-Za-zА-Яа-яЁё]+(?:-[0-9A-Za-zА-Яа-яЁё]+)*")

def load(folder=DIR):
    vo = {}
    for i in range(1, 9):
        text = open(os.path.join(folder, f'm{i}.md'), encoding='utf-8').read()
        text = re.sub(r'(?m)^<a id="[^"]*"></a>$', '', text)
        for block in re.split(r'(?m)^## ', text)[1:]:
            head, body = block.split('\n', 1)
            num = re.match(r'\d+\.\d+', head).group(0)
            vo[num] = [p.strip() for p in body.split('\n\n') if p.strip() and not p.strip().startswith('Слов: ')]
    assert len(vo) == 80, len(vo)
    return vo

def words(paragraphs):
    return len(WORD.findall(' '.join(paragraphs)))

def seconds(paragraphs):
    return round(words(paragraphs) / PER_MIN * 60)

def clock(paragraphs):
    s = seconds(paragraphs)
    assert s <= LIMIT, paragraphs[0]
    return f'{s // 60}:{s % 60:02d}'
