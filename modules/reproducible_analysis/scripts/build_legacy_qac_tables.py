#!/usr/bin/env python3
"""Rebuild the three unique QAC frequency tables formerly in Frequency_CSV_Pack.

These are QAC/Treebank morphology v0.4 populations. They are intentionally
separate from the QUL vocabulary tables and from MASAQ word-role tables.
"""
from __future__ import annotations
import argparse, csv, collections, re
from pathlib import Path


def parse_location(value: str):
    m = re.fullmatch(r"\((\d+):(\d+):(\d+):(\d+)\)", (value or '').strip())
    return tuple(map(int, m.groups())) if m else None


def read_quranic(path: Path):
    with path.open('r', encoding='utf-16', newline='') as f:
        return list(csv.DictReader(f, delimiter='\t'))


def write_csv(path: Path, headers, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(headers)
        writer.writerows(rows)


def frequency_table(rows, value_field, headers):
    groups = collections.defaultdict(lambda: {'count': 0, 'words': set(), 'ayahs': set(), 'surahs': set()})
    for row in rows:
        label = (row.get(value_field) or '').strip()
        if not label or label in {'_', '-', 'ـ'}:
            continue
        loc = parse_location(row.get('location', ''))
        if not loc:
            continue
        surah, ayah, word, _segment = loc
        g = groups[label]
        g['count'] += 1
        g['words'].add((surah, ayah, word))
        g['ayahs'].add((surah, ayah))
        g['surahs'].add(surah)
    denominator = sum(x['count'] for x in groups.values())
    ordered = sorted(groups.items(), key=lambda kv: -kv[1]['count'])  # stable ties preserve first occurrence in the source Treebank
    cumulative = 0
    output = []
    for rank, (label, g) in enumerate(ordered, 1):
        n = g['count']
        cumulative += n
        output.append([
            rank, label, n,
            (n / denominator * 100) if denominator else 0,
            cumulative,
            (cumulative / denominator * 100) if denominator else 0,
            len(g['words']), len(g['ayahs']), len(g['surahs'])
        ])
    return output, denominator


def build(grammar_dir: Path, out_dir: Path):
    rows = read_quranic(grammar_dir / 'Quranic.csv')
    stems = [r for r in rows if (r.get('segment') or '').strip().upper() == 'STEM']

    lemma_rows, lemma_den = frequency_table(stems, 'lemma_ar', [
        'rank','lemma_arabic','frequency_segment_annotations','percentage_of_annotated_segments',
        'cumulative_frequency','cumulative_percentage','unique_word_positions','unique_ayahs','unique_surahs'])
    root_rows, root_den = frequency_table(stems, 'root_ar', [
        'rank','root_arabic','frequency_segment_annotations','percentage_of_annotated_segments',
        'cumulative_frequency','cumulative_percentage','unique_word_positions','unique_ayahs','unique_surahs'])

    verbs = [r for r in stems if (r.get('pos') or '').strip() == 'V']
    mood_groups = collections.defaultdict(lambda: {'count':0,'words':set(),'ayahs':set(),'surahs':set()})
    for row in verbs:
        loc = parse_location(row.get('location',''))
        if not loc:
            continue
        label = (row.get('verb_mood') or '').strip()
        if label in {'', '_', '-'}:
            label = 'INDICATIVE (default)'
        else:
            label = label.replace('MOOD:', '')
        surah, ayah, word, _segment = loc
        g=mood_groups[label]; g['count'] += 1
        g['words'].add((surah,ayah,word)); g['ayahs'].add((surah,ayah)); g['surahs'].add(surah)
    mood_den = sum(g['count'] for g in mood_groups.values())
    cumulative=0; mood_rows=[]
    for rank,(label,g) in enumerate(sorted(mood_groups.items(),key=lambda kv:(-kv[1]['count'],kv[0])),1):
        n=g['count']; cumulative+=n
        mood_rows.append([rank,label,n,n/mood_den*100 if mood_den else 0,cumulative,cumulative/mood_den*100 if mood_den else 0,
                          len(g['words']),len(g['ayahs']),len(g['surahs'])])

    write_csv(out_dir/'vocabulary_lemma_frequency_qac.csv',
      ['rank','lemma_arabic','frequency_segment_annotations','percentage_of_annotated_segments','cumulative_frequency','cumulative_percentage','unique_word_positions','unique_ayahs','unique_surahs'],lemma_rows)
    write_csv(out_dir/'vocabulary_root_frequency_qac.csv',
      ['rank','root_arabic','frequency_segment_annotations','percentage_of_annotated_segments','cumulative_frequency','cumulative_percentage','unique_word_positions','unique_ayahs','unique_surahs'],root_rows)
    write_csv(out_dir/'sarf_verb_mood_frequency.csv',
      ['rank','verb_mood','frequency','percentage_of_verb_occurrences','cumulative_frequency','cumulative_percentage','unique_word_positions','unique_ayahs','unique_surahs'],mood_rows)

    print(f'QAC Treebank rows: {len(rows):,}; STEM rows: {len(stems):,}; verb STEM rows: {len(verbs):,}')
    print(f'Lemma-labelled STEM rows: {lemma_den:,}; root-labelled STEM rows: {root_den:,}; mood denominator: {mood_den:,}')
    return {'treebank_rows':len(rows),'stem_rows':len(stems),'verb_stem_rows':len(verbs),
            'lemma_segment_rows':lemma_den,'root_segment_rows':root_den,'mood_verb_rows':mood_den}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--grammar-dir',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    build(args.grammar_dir,args.output_dir)

if __name__=='__main__':
    main()
