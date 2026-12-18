"""SJIS string scanner: runs(data) -> [(off,bytes)]"""
import sys,re
L=rb'(?:[\x81-\x9f\xe0-\xfc][\x40-\x7e\x80-\xfc]|[\x20-\x7e\xa1-\xdf\x0a\x0d\x09])'
R=re.compile(L+rb'{2,}')
def isj(s):
    try:t=s.decode('cp932')
    except: return False
    return any('぀'<=c<='ヿ' or '一'<=c<='鿿' or 'ｦ'<=c<='ﾟ' for c in t)
def runs(d):
    return [(m.start(),m.group()) for m in R.finditer(d) if isj(m.group())]
