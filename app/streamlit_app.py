#!/usr/bin/env python3
"""Streamlit front-end for the unified Coverage Planner CLI."""
from __future__ import annotations
import csv, json, subprocess, sys
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

ROOT=Path(__file__).resolve().parents[1]
PLANNER=ROOT/'modules'/'coverage_planner'/'coverage_planner.py'
WORD=ROOT/'output'/'indopak-nastaleeq-wbw-grammar-normalized.json'
SENT=ROOT/'output'/'indopak-nastaleeq-sentence-grammar-normalized.json'
QAC=ROOT/'data'/'Quranic'/'Quranic.csv'
OUT=ROOT/'output'/'coverage'
SARF=['verb_form','verb_aspect','derived_nouns','verb_voice','prefix','suffix','nominal_state','person','gender','number']
NAHW=['rel_label','constituent_label','special_group','nominal_case','verb_mood']

def read_csv(path:Path):
    if not path.exists(): return []
    with path.open('r',encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))

def main():
    st.set_page_config(page_title='Quran Coverage Planner',layout='wide')
    st.title('Quran Coverage Planner')
    st.caption('Ranks Quran vocabulary and selected Sarf/Nahw features, plots cumulative word coverage and builds a study list.')
    if not WORD.exists() or not SENT.exists():
        st.warning('Build the grammar layers first: run `./run_all.sh 00 01 02 03`.')
        st.stop()
    with st.sidebar:
        st.header('Coverage settings')
        target=st.slider('Target coverage (%)',min_value=1,max_value=100,value=80)
        denominator=st.radio('Coverage denominator',['all','annotated'],format_func=lambda x:'All Quranic words' if x=='all' else 'Annotated words')
        window=st.number_input('Slowdown window (ranked items)',min_value=1,max_value=1000,value=25)
        threshold=st.number_input('Slowdown threshold (percentage points)',min_value=0.0,max_value=10.0,value=0.5,step=0.1,format='%.1f')
        st.divider()
        st.subheader('Feature dimensions')
        sarf=st.selectbox('Sarf field',SARF,index=0)
        nahw=st.selectbox('Nahw field',NAHW,index=0)
        st.divider()
        st.subheader('Study-list sizes')
        n_lemma=st.number_input('Vocabulary lemmas',min_value=0,max_value=10000,value=50)
        n_root=st.number_input('Roots',min_value=0,max_value=10000,value=50)
        n_sarf=st.number_input('Sarf items',min_value=0,max_value=10000,value=20)
        n_nahw=st.number_input('Nahw items',min_value=0,max_value=10000,value=20)
        run=st.button('Build coverage plan',type='primary',use_container_width=True)
    if run:
        cmd=[sys.executable,str(PLANNER),'--word-layer',str(WORD),'--sentence-layer',str(SENT),'--quranic-csv',str(QAC),'--out-dir',str(OUT),
             '--target-coverage',str(target),'--denominator',denominator,'--slowdown-window',str(window),'--slowdown-threshold',str(threshold),
             '--sarf-field',sarf,'--nahw-field',nahw,'--study-size-lemma',str(n_lemma),'--study-size-root',str(n_root),
             '--study-size-sarf',str(n_sarf),'--study-size-nahw',str(n_nahw)]
        with st.spinner('Building coverage tables and study plan...'):
            result=subprocess.run(cmd,cwd=ROOT,capture_output=True,text=True)
        if result.returncode:
            st.error('Coverage build failed')
            st.code(result.stderr or result.stdout)
        else:
            st.session_state['coverage_settings']={'target':target,'denominator':denominator,'sarf':sarf,'nahw':nahw}
            st.success('Coverage plan generated.')
            st.code(result.stdout)
    summary_path=OUT/'coverage_summary.json'
    if not summary_path.exists():
        st.info('Set the options in the sidebar and select **Build coverage plan**.')
        st.stop()
    summary=json.loads(summary_path.read_text(encoding='utf-8'))
    settings=summary['settings']; combined=summary['combined_strict_coverage']
    st.subheader('Overall results')
    a,b,c,d=st.columns(4)
    a.metric('Written word tokens',f"{summary['build']['written_word_tokens']:,}")
    b.metric('Dimensions ranked',len(summary['dimensions']))
    c.metric('Target coverage',f"{settings['target_coverage_pct']:.1f}%")
    d.metric('Strict selected-list coverage',f"{combined['strict_selected_coverage_pct']:.2f}%")
    st.caption(f"Strict combined coverage: {combined['words_with_all_three_dimensions']:,} words have a lemma plus the selected Sarf and Nahw values; {combined['words_covered_by_selected_study_lists']:,} are covered by all three selected study lists.")
    st.subheader('Coverage curves')
    html=OUT/'coverage_curves.html'
    if html.exists(): components.html(html.read_text(encoding='utf-8'),height=520,scrolling=True)
    st.subheader('Data quality and availability')
    st.dataframe(read_csv(OUT/'coverage_data_quality.csv'),use_container_width=True,hide_index=True)
    st.subheader('Combined coverage')
    st.dataframe(read_csv(OUT/'combined_coverage_summary.csv'),use_container_width=True,hide_index=True)
    st.subheader('Study plan')
    st.dataframe(read_csv(OUT/'my_quran_study_plan.csv'),use_container_width=True,hide_index=True)
    dimensions=sorted(summary['dimensions'])
    selected=st.selectbox('Inspect ranked dimension',dimensions)
    st.dataframe(read_csv(OUT/f'{selected}.csv'),use_container_width=True,hide_index=True)
    st.download_button('Download study plan CSV',(OUT/'my_quran_study_plan.csv').read_bytes(),file_name='my_quran_study_plan.csv',mime='text/csv')

if __name__=='__main__': main()
