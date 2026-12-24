#!/usr/bin/env python3
# Joins the tvsrc MNQ.m1 csv (time_utc_close;open;...) and a DayJournalNQ MNQ-*.m1.csv.gz
# (time = bar open, UTC seconds) into one m1 series, bar open times in UTC.
# usage: prep.py MNQ.m1.csv journal.m1.csv.gz shift out.pkl
#   shift: points added to the csv to match the journal contract (rolls.txt), e.g. 273
import sys
import pandas as pd

cols = ["open", "high", "low", "close"]
m = pd.read_csv(sys.argv[1], sep=";")
m["t"] = pd.to_datetime(m.time_utc_close) - pd.Timedelta(minutes=1)
m = m.set_index("t")[cols] + float(sys.argv[3])
j = pd.read_csv(sys.argv[2])
j["t"] = pd.to_datetime(j.time, unit="s")
j = j.set_index("t")[cols]
a = pd.concat([m[m.index < j.index[0]], j])
a.to_pickle(sys.argv[4])
print(len(a), a.index[0], a.index[-1])
