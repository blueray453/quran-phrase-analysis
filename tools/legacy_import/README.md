# Optional legacy Treebank conversion utility

`convert_treebank.py` is preserved from the phrase-analysis branch as a one-off
converter for the earlier compact, per-surah word JSON representation. It is not
used by the canonical 00–16 pipeline: the current grammar builder reads the
canonical `data/Quranic/Quranic.csv` source directly. The script imports pandas
and should only be used for reproducing that legacy representation.
