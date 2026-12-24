"""Published field-experiment summary: Benghanem et al. Sustainability 15 (2023) 14831.
The four ordinal bands pair separate dust and thermal tests for a decision stress
scenario; they are not simultaneous observations or frequency bins.
"""
from fractions import Fraction as F
NAMES=("Monocrystalline","Polycrystalline")
BANDS=("Low","Medium-low","Medium-high","High")
DUST_G=("467-472","620-682","813-861","1010-1039")
THERMAL_G=("439-499","641-651","829-959","1013-1022")
LOSS_DUST=tuple(tuple(map(F,r.split())) for r in ("8.09 6.39 6.36 6.11","10.21 5.90 3.57 1.65"))
LOSS_THERMAL=tuple(tuple(map(F,r.split())) for r in ("9 19.24 20.6 15.5","21 27.75 17.47 14.37"))
# Retained power fraction (not conversion efficiency or rated power).
X=tuple(tuple(tuple(1-z/100 for z in stress[i]) for stress in (LOSS_DUST,LOSS_THERMAL)) for i in range(2))
W=(F(1,4),)*4
