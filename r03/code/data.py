"""Publicly reported numeric facts; see SOURCE.md for attribution and scope."""
from fractions import Fraction as F
def rows(s): return tuple(tuple(F(x) for x in r.split()) for r in s.strip().splitlines())
PARENT_X=rows("""
.78 .65 .60 .978 .80
.92 .80 .72 .968 .70
.88 .88 .85 .989 .65
""")
QATAR_RAW=rows("""
19.4 -.28 .97
20.6 -.26 .80
20.0 -.32 .96
20.4 -.35 .91
18.8 -.38 .99
18.4 -.36 .94
18.1 -.36 .93
18.6 -.37 1.00
""")
JRC_RAW=rows("""
1.8497 331.7 275.8 57.9
1.8497 330.0 273.3 57.7
1.7130 342.7 290.8 61.9
1.7130 340.2 288.8 61.6
1.7677 395.0 337.7 70.4
1.7677 392.7 335.9 70.1
1.6743 329.9 289.7 60.4
2.4751 391.5 330.8 61.2
.7200 123.4 102.2 22.2
1.2281 183.2 160.6 32.3
1.2281 189.1 164.6 31.8
.7200 95.9 80.8 16.0
""")
CASES={
 "parent": (("PERC","TOPCon","HJT"),("efficiency","thermal","dust","UV","cost benefit"),PARENT_X,tuple(map(F,(".173",".228",".258",".207",".134")))),
 "qatar": (("SHJ-M1","SHJ-M5","TOPCon-M3","TOPCon-M2","PERC-M3","PERC-C-M4","PERC-M-M4","PERC-M7"),("rated PCE / 25%","hot retention proxy","measured PRstd"),tuple((a/25,1+b/2,c) for a,b,c in QATAR_RAW),(F(1,3),)*3),
 "jrc": (("VQ61","VQ62","VQ63","VQ64","VQ65","VQ66","UM85","VE89","WT73","UF609","UF610","WT74"),("1000W/m2 25C","1000W/m2 75C","200W/m2 50C"),tuple((b/(a*250),c/(a*250),d/(a*50)) for a,b,c,d in JRC_RAW),(F(1,3),)*3),
 "counterexample": (("A","B","C"),("c1","c2"),rows(".5 .5\n.9 .3\n.3 .9"),(F(1,2),)*2),
}
