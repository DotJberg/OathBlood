; Every instrument here is made from raw waves, noise and plucked-string maths. No recordings are used.
sr = 48000
ksmps = 16
nchnls = 2
0dbfs = 1
seed 7
massign 0, 0
massign 1, 1
massign 2, 2
massign 3, 3
massign 4, 4
massign 5, 5
massign 6, 6
massign 7, 7
massign 8, 8
massign 9, 9
massign 10, 10
massign 11, 11
massign 12, 12
massign 13, 13
massign 14, 14
massign 15, 15
massign 16, 16
gaL init 0
gaR init 0
gaSendL init 0
gaSendR init 0
giSine ftgen 0, 0, 16384, 10, 1

; pan 0 is left, 1 is right; send is the share that goes to the hall
opcode Out, 0, akk
  asig, kpan, ksend xin
  asig = asig * table(int(p1), giMix)
  aL = asig * cos(kpan * 1.5708)
  aR = asig * sin(kpan * 1.5708)
  gaL += aL
  gaR += aR
  gaSendL += aL * ksend
  gaSendR += aR * ksend
endop

instr 1 ; recorder: near-sine tone, breath, late vibrato
  icps = cpsmidi()
  ivel veloc 0, 1
  iatt = 0.045 + rnd(0.015)
  kenv linsegr 0, iatt, 1, 0.12, 0.86, 1, 0.86, 0.11, 0
  kvdep linseg 0, 0.28, 0, 0.35, 1, 1, 1
  kvib oscili 0.0055 * kvdep, 5.1 + rnd(0.5), giSine
  kscoop expseg 0.985, 0.05, 1, 1, 1
  kdrift randi 0.0012, 3
  kcps = icps * kscoop * (1 + kvib + kdrift)
  a1 oscili 1, kcps, giSine
  a2 oscili 0.10 + 0.12 * ivel, kcps * 2, giSine
  a3 oscili 0.13 + 0.12 * ivel, kcps * 3, giSine
  a4 oscili 0.03, kcps * 4, giSine
  a5 oscili 0.035, kcps * 5, giSine
  anoise noise 1, 0
  abreath reson anoise, icps * 2, icps * 0.8, 2
  achiff reson anoise, icps * 3, icps * 1.5, 2
  kchiff linseg 1, 0.05, 0, 1, 0
  ktrem = 1 + kvib * 14
  asig = (a1 + a2 + a3 + a4 + a5) * ktrem + abreath * 0.045 + achiff * kchiff * 0.14
  asig butterlp asig, 7000
  Out asig * kenv * (0.050 + 0.098 * ivel), k(0.58), k(0.42)
endin

instr 2 ; horn: brightness follows breath
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.07, 1, 0.18, 0.80, 2, 0.74, 0.16, 0
  kvib oscili 0.0025, 4.6, giSine
  kscoop expseg 0.975, 0.07, 1, 1, 1
  kcps = icps * kscoop * (1 + kvib)
  kidx = (0.5 + 2.3 * ivel) * kenv
  a1 foscili 1, kcps, 1, 1, kidx, giSine
  a2 foscili 1, kcps * 1.0025, 1, 1, kidx * 0.8, giSine
  a3 foscili 0.5, kcps * 0.998, 1, 2, kidx * 0.35, giSine
  asig = a1 + a2 + a3
  asig butterlp asig, 700 + 2600 * kenv * ivel
  asig pareq asig, 420, 1.5, 0.9
  Out asig * kenv * (0.020 + 0.050 * ivel), k(0.36), k(0.55)
endin

instr 3 ; strings: a section of slightly mistuned players
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.22, 0.8, 0.5, 1, 2, 0.92, 0.42, 0
  k1 randi 0.0035, 4.1, 0.11
  k2 randi 0.0035, 4.7, 0.32
  k3 randi 0.0035, 3.9, 0.53
  k4 randi 0.0035, 5.0, 0.74
  kv1 oscili 0.0036, 5.3 + rnd(0.4), giSine
  kv2 oscili 0.0036, 5.8 + rnd(0.4), giSine
  a1 vco2 0.25, icps * (1 + k1 + kv1)
  a2 vco2 0.25, icps * (1.0022 + k2 + kv2)
  a3 vco2 0.25, icps * (0.9979 + k3 + kv2)
  a4 vco2 0.25, icps * (1.0009 + k4 + kv1)
  kcut = 650 + 2300 * kenv * ivel + icps
  aL butterlp a1 + a3, kcut
  aR butterlp a2 + a4, kcut
  aL pareq aL, 300, 1.5, 1.1
  aR pareq aR, 300, 1.5, 1.1
  aL pareq aL, 2600, 1.35, 1.2
  aR pareq aR, 2600, 1.35, 1.2
  aL buthp aL, 120
  aR buthp aR, 120
  iamp = 0.035 + 0.075 * ivel
  Out aL * kenv * iamp, k(0.18), k(0.5)
  Out aR * kenv * iamp, k(0.82), k(0.5)
endin

instr 4 ; lute: two plucked strings per note and a wooden body
  icps = cpsmidi()
  ivel veloc 0, 1
  xtratim 0.9
  krel release
  kdamp linsegr 1, 1, 1, 0.9, 0
  a1 pluck 1, icps, icps, 0, 1
  a2 pluck 1, icps * 1.0016, icps * 1.0016, 0, 1
  asig = a1 + a2 * 0.8
  kbright expseg 5200 + 3500 * ivel, 0.5, 1700, 2, 700
  asig butterlp asig, kbright
  ab1 reson asig, 118, 40, 1
  ab2 reson asig, 215, 55, 1
  ab3 reson asig, 430, 90, 1
  aclick noise 1, 0
  aclick butterbp aclick, 2400, 1800
  kclick expseg 1, 0.012, 0.001, 1, 0.001
  asig = asig + ab1 * 0.16 + ab2 * 0.18 + ab3 * 0.12 + aclick * kclick * 0.25
  asig buthp asig, 60
  kdec expseg 1, 2.4, 0.35, 2, 0.05
  adel delay asig * kdec * kdamp, 0.002 + rnd(0.009)
  Out adel * (0.09 + 0.24 * ivel) * (0.92 + rnd(0.16)), k(0.42), k(0.26)
endin

instr 5 ; bowed bass
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.09, 1, 0.4, 0.82, 2, 0.75, 0.22, 0
  kvib oscili 0.0025, 4.8, giSine
  a1 vco2 0.5, icps * (1 + kvib)
  a2 vco2 0.4, icps * (1.0018 + kvib)
  a3 oscili 0.55, icps, giSine
  asig butterlp a1 + a2, 260 + 900 * ivel * kenv + icps
  asig pareq asig, 190, 1.5, 1
  asig = asig + a3
  asig buthp asig, 32
  Out asig * kenv * (0.05 + 0.115 * ivel), k(0.52), k(0.22)
endin

instr 6 ; drums, by note: C frame drum, E tabor, G shaker
  inote notnum
  ivel veloc 0, 1
  ivel = ivel * (0.9 + rnd(0.2))
  xtratim 1.4
  krel release
  anoise noise 1, 0
  if inote == 60 then
    kf expseg 118, 0.045, 72, 1, 66
    a1 oscili 1, kf, giSine
    a2 oscili 0.45, kf * 1.59, giSine
    a3 oscili 0.25, kf * 2.14, giSine
    a4 oscili 0.18, kf * 2.65, giSine
    k1 expseg 1, 0.55, 0.05, 1.2, 0.0005
    k2 expseg 1, 0.20, 0.05, 1.2, 0.0005
    khit expseg 1, 0.018, 0.01, 1, 0.0005
    ahit butterbp anoise, 950, 1400
    Out (a1 * k1 + (a2 + a3 + a4) * k2 + ahit * khit * 0.9) * 0.40 * ivel, k(0.5), k(0.35)
  elseif inote == 64 then
    kf expseg 235, 0.03, 188, 1, 184
    a1 oscili 1, kf, giSine
    a2 oscili 0.5, kf * 1.59, giSine
    k1 expseg 1, 0.12, 0.03, 1, 0.0005
    ksn expseg 1, 0.14, 0.03, 1, 0.0005
    asn butterbp anoise, 3300, 3800
    Out ((a1 + a2) * k1 * 0.5 + asn * ksn * 0.65) * 0.17 * ivel, k(0.64), k(0.40)
  else
    ksh expseg 0.02, 0.035, 1, 0.06, 0.05, 1, 0.0005
    ash butterhp anoise, 5200
    Out ash * ksh * 0.075 * ivel, k(0.30), k(0.25)
  endif
endin

instr 7 ; harp: a long soft string, plucked with the finger's flesh
  icps = cpsmidi()
  ivel veloc 0, 1
  xtratim 1.6
  krel release
  kdamp linsegr 1, 1, 1, 1.6, 0
  a1 pluck 1, icps, icps, 0, 1
  a2 oscili 0.55, icps, giSine
  a3 oscili 0.16, icps * 2.001, giSine
  kbright expseg 1700 + 3200 * ivel + icps, 0.35, 900 + icps, 3, 500 + icps * 0.5
  a1 butterlp a1, kbright
  k1 expseg 1, 1.9, 0.22, 3, 0.01
  k2 expseg 1, 0.6, 0.15, 3, 0.002
  ab reson a1, 190, 60, 1
  asig = (a1 * 0.9 + ab * 0.14 + a2 * k1 + a3 * k2) * k1 * kdamp
  anail noise 1, 0
  anail butterbp anail, 3600, 2600
  knail expseg 1, 0.014, 0.001, 1, 0.0005
  asig = asig + anail * knail * 0.22 * ivel
  asig buthp asig, 55
  katt linseg 0, 0.003, 1, 1, 1
  adel delay asig * katt, 0.001 + rnd(0.008)
  ; low strings stand on the left, high ones on the right
  Out adel * (0.06 + 0.17 * ivel), k(limit(0.25 + (notnum() - 40) / 90, 0.2, 0.8)), k(0.45)
endin

instr 8 ; hurdy-gurdy: a wheel rubs the strings, and a loose bridge buzzes on strong notes
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.05, 1, 1, 1, 0.10, 0
  kwheel oscili 0.10, 2.9 + rnd(0.2), giSine
  kdrift randi 0.0018, 5
  a1 vco2 0.5, icps * (1 + kdrift)
  a2 vco2 0.35, icps * (1.0028 - kdrift)
  a3 vco2 0.22, icps * 2.001 * (1 + kdrift), 2, 0.3
  asrc = a1 + a2 + a3
  ab1 reson asrc, 480, 130, 1
  ab2 reson asrc, 1150, 220, 1
  ab3 reson asrc, 2450, 420, 1
  asig = asrc * 0.25 + ab1 * 0.42 + ab2 * 0.36 + ab3 * 0.30
  kbuzz expseg 1, 0.13, 0.12, 2, 0.06
  abuzz butterhp tanh(asrc * 5), 2600
  asig = asig + abuzz * kbuzz * ivel * ivel * 0.17
  asig butterlp asig, 5200
  asig buthp asig, 90
  Out asig * (1 + kwheel) * kenv * (0.066 + 0.150 * ivel), k(0.40), k(0.34)
endin

instr 9 ; choir of formants: quiet notes close to "oo", loud ones open to "ah"
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.30, 0.85, 0.5, 1, 3, 0.94, 0.55, 0
  k1 randi 0.006, 3.1, 0.13
  k2 randi 0.006, 3.7, 0.37
  k3 randi 0.006, 2.9, 0.59
  k4 randi 0.006, 3.4, 0.83
  kv1 oscili 0.006, 5.0 + rnd(0.5), giSine
  kv2 oscili 0.006, 5.6 + rnd(0.5), giSine
  a1 vco2 0.3, icps * (0.9965 + k1 + kv1)
  a2 vco2 0.3, icps * (1.0030 + k2 + kv2)
  a3 vco2 0.3, icps * (1.0008 + k3 + kv2)
  a4 vco2 0.3, icps * (0.9988 + k4 + kv1)
  an noise 0.05, 0
  aL = a1 + a3 + an
  aR = a2 + a4 + an
  kopen = limit(ivel * kenv * 1.25, 0, 1)
  kf1 = 380 + 300 * kopen
  kf2 = 760 + 380 * kopen
  aL1 reson aL, kf1, 150, 1
  aL2 reson aL, kf2, 170, 1
  aL3 reson aL, 2650, 190, 1
  aL4 reson aL, 3200, 240, 1
  aR1 reson aR, kf1 * 1.04, 150, 1
  aR2 reson aR, kf2 * 1.03, 170, 1
  aR3 reson aR, 2740, 190, 1
  aR4 reson aR, 3300, 240, 1
  aLo = aL1 + aL2 * 0.5 + (aL3 * 0.16 + aL4 * 0.09) * kopen + aL * 0.03
  aRo = aR1 + aR2 * 0.5 + (aR3 * 0.16 + aR4 * 0.09) * kopen + aR * 0.03
  aLo buthp aLo, 210
  aRo buthp aRo, 210
  iamp = 0.10 + 0.24 * ivel
  Out aLo * kenv * iamp, k(0.22), k(0.65)
  Out aRo * kenv * iamp, k(0.78), k(0.65)
endin

instr 10 ; bowed glass: hollow, late to speak, and it slides a little out of true
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.45, 1, 2, 0.8, 0.8, 0
  kbend oscili 0.005, 0.31 + rnd(0.2), giSine, rnd(1)
  krub randi 0.35, 17
  kcps = icps * (1 + kbend)
  a1 oscili 1, kcps, giSine
  a2 oscili 0.42, kcps * 2.76, giSine
  a3 oscili 0.20, kcps * 5.40, giSine
  a4 oscili 0.5, kcps * 1.012, giSine
  an noise 1, 0
  an reson an, kcps * 2.76, 60, 2
  asig = (a1 + a4 + a2 * kenv * 0.6 + a3 * kenv * kenv * 0.4) * (1 + krub * 0.3) + an * 0.12
  Out asig * kenv * (0.020 + 0.050 * ivel), k(0.3 + rnd(0.4)), k(0.8)
endin

instr 11 ; bell: hum, prime, minor third, fifth and octave, each fading at its own pace
  icps = cpsmidi()
  ivel veloc 0, 1
  xtratim 3.5
  krel release
  kdamp linsegr 1, 1, 1, 3.5, 0
  iring = limit(5 * (400 / icps) ^ 0.35, 2, 7)
  kh expseg 0.8, iring, 0.02, 2, 0.001
  kp expseg 1, iring * 0.7, 0.01, 2, 0.001
  kt expseg 0.9, iring * 0.5, 0.01, 2, 0.001
  kn expseg 0.8, iring * 0.25, 0.01, 2, 0.001
  ku expseg 0.7, iring * 0.10, 0.01, 2, 0.001
  a0 oscili kh * 0.6, icps * 0.5, giSine
  a1 oscili kp * 0.5, icps, giSine
  a1b oscili kp * 0.3, icps * 1.0024, giSine
  a2 oscili kt * 0.32, icps * 1.19, giSine
  a3 oscili kn * 0.28, icps * 1.5, giSine
  a4 oscili kp * 0.6, icps * 2.0, giSine
  a5 oscili ku * 0.35, icps * 2.52, giSine
  a6 oscili ku * 0.28, icps * 2.99, giSine
  a7 oscili ku * 0.25, icps * 4.12, giSine
  a8 oscili ku * 0.18, icps * 5.43, giSine
  an noise 1, 0
  an butterbp an, 3200, 2600
  kn2 expseg 1, 0.02, 0.001, 1, 0.0005
  asig = a0 + a1 + a1b + a2 + a3 + a4 + a5 + a6 + a7 + a8 + an * kn2 * 0.4
  katt linseg 0, 0.002, 1, 1, 1
  Out asig * katt * kdamp * (0.03 + 0.12 * ivel), k(0.62), k(0.6)
endin

instr 12 ; war drums, by note: C great drum, D its rim, E clashing iron, F low drum, G clicking shells; c, d and f an octave up are the battle set, hit harder
  inote notnum
  ivel veloc 0, 1
  ivel = ivel * (0.9 + rnd(0.2))
  xtratim 2.2
  krel release
  anoise noise 1, 0
  adel init 0
  if inote == 72 || inote == 77 then
    ihigh = (inote == 72 ? 1 : 1.55) * (0.98 + rnd(0.04))
    kf expseg 190 * ihigh, 0.035, 92 * ihigh, 1, 84 * ihigh
    a1 oscili 1, kf, giSine
    a2 oscili 0.75, kf * 1.59, giSine
    a3 oscili 0.55, kf * 2.14, giSine
    a4 oscili 0.40, kf * 2.92, giSine
    k1 expseg 1, 0.55, 0.04, 1.5, 0.0005
    k2 expseg 1, 0.24, 0.04, 1.2, 0.0005
    khit expseg 1, 0.045, 0.02, 1, 0.0005
    kskin expseg 1, 0.16, 0.02, 1, 0.0005
    ahit butterbp anoise, 1500, 2200
    askin butterbp anoise, 330, 380
    adel = tanh((a1 * k1 + (a2 + a3 + a4) * k2 + askin * kskin * 2.2 + ahit * khit * 1.5) * 1.5) * 0.42
    kpan = (inote == 72 ? 0.46 : 0.60)
  elseif inote == 74 then
    k1 expseg 1, 0.06, 0.02, 1, 0.0005
    a1 oscili 0.7, 430 * (0.98 + rnd(0.04)), giSine
    a2 oscili 0.4, 710, giSine
    ahit butterbp anoise, 1300, 1400
    adel = (a1 + a2 + ahit) * k1 * 0.24
    kpan = 0.36
  elseif inote == 60 || inote == 65 then
    ilow = (inote == 60 ? 1 : 0.72) * (0.985 + rnd(0.03))
    kf expseg 128 * ilow, 0.05, 61 * ilow, 1, 55 * ilow
    a1 oscili 1, kf, giSine
    a2 oscili 0.55, kf * 1.59, giSine
    a3 oscili 0.35, kf * 2.30, giSine
    k1 expseg 1, 1.0, 0.04, 1.5, 0.0005
    k2 expseg 1, 0.28, 0.05, 1.2, 0.0005
    khit expseg 1, 0.03, 0.02, 1, 0.0005
    ahit butterbp anoise, 620, 900
    asl butterbp anoise, 2600, 2200
    adel = tanh((a1 * k1 + (a2 + a3) * k2 + ahit * khit * 1.9 + asl * khit * 0.9 * ivel) * 1.3) * 0.40
    kpan = 0.5
  elseif inote == 62 then
    k1 expseg 1, 0.05, 0.02, 1, 0.0005
    a1 oscili 0.6, 890 * (0.99 + rnd(0.02)), giSine
    a2 oscili 0.4, 1470, giSine
    ahit butterbp anoise, 2300, 2000
    adel = (a1 + a2 + ahit * 0.8) * k1 * 0.30
    kpan = 0.36
  elseif inote == 64 || inote == 76 then
    k1 expseg 1, 0.5, 0.01, 1, 0.0005
    k2 expseg 1, 0.09, 0.01, 1, 0.0005
    a1 oscili 0.4, 1130, giSine
    a2 oscili 0.5, 1130 * 1.483, giSine
    a3 oscili 0.5, 1130 * 2.17, giSine
    a4 oscili 0.4, 1130 * 3.41, giSine
    a5 oscili 0.3, 1130 * 4.93, giSine
    ahit butterhp anoise, 4000
    adel = ((a1 + a2 + a3) * k1 + (a4 + a5) * k2 + ahit * k2 * 0.5) * 0.15
    kpan = 0.68
  else
    k1 expseg 1, 0.022, 0.01, 1, 0.0005
    a1 oscili 0.7, 2300 + rnd(900), giSine
    a2 oscili 0.4, 4100 + rnd(1500), giSine
    ahit butterbp anoise, 5200, 3000
    adel = (a1 + a2 + ahit) * k1 * 0.26
    kpan = 0.2 + rnd(0.6)
  endif
  Out adel * ivel, kpan, k(0.42)
endin

instr 13 ; fiddle: one bold player close by, with bite at the start of the bow
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.028, 1, 0.10, 0.80, 1, 0.84, 0.09, 0
  kvdep linseg 0, 0.16, 0, 0.25, 1, 1, 1
  kvib oscili 0.0062 * kvdep, 5.7 + rnd(0.4), giSine
  kdrift randi 0.0015, 7
  kscoop expseg 0.985, 0.04, 1, 1, 1
  a1 vco2 0.7, icps * (1 + kvib + kdrift) * kscoop
  an noise 1, 0
  kbite expseg 1, 0.05, 0.12, 1, 0.08
  an butterbp an, 3000, 2600
  asrc = a1 + an * kbite * 0.10
  ab1 reson asrc, 290, 70, 1
  ab2 reson asrc, 540, 110, 1
  ab3 reson asrc, 1250, 350, 1
  ab4 reson asrc, 2700, 700, 1
  asig = asrc * 0.20 + ab1 * 0.32 + ab2 * 0.42 + ab3 * 0.18 + ab4 * 0.22
  kswell linseg 1, 0.25, 0.80, 0.55, 1.12, 0.8, 0.85, 1, 0.95
  asig butterlp asig, 2600 + 3000 * ivel * kswell
  asig = asig * kswell
  asig buthp asig, 170
  Out asig * kenv * (0.095 + 0.225 * ivel), k(0.62), k(0.38)
endin

instr 14 ; low brass: three broad horns that snarl when pushed
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.045, 1, 0.20, 0.78, 2, 0.72, 0.15, 0
  kswell linseg 0.6, 0.08, 1, 0.3, 0.75, 2, 0.7
  kscoop expseg 0.97, 0.06, 1, 1, 1
  k1 randi 0.002, 4.3, 0.2
  k2 randi 0.002, 3.8, 0.6
  a1 vco2 0.4, icps * (1 + k1) * kscoop
  a2 vco2 0.4, icps * (1.0026 + k2) * kscoop
  a3 vco2 0.4, icps * (0.9975 + k1) * kscoop
  kcut = 260 + icps * 1.5 + 3400 * ivel * ivel * kswell * kenv
  aL butterlp a1 + a2 * 0.5, kcut
  aR butterlp a3 + a2 * 0.5, kcut
  aL pareq aL, 520, 1.6, 0.9
  aR pareq aR, 520, 1.6, 0.9
  aL buthp aL, 45
  aR buthp aR, 45
  iamp = 0.05 + 0.13 * ivel
  Out aL * kenv * iamp, k(0.30), k(0.42)
  Out aR * kenv * iamp, k(0.66), k(0.42)
endin

instr 15 ; bowed psaltery: a thin bright string that rings on after the bow leaves it
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.07, 1, 0.3, 0.8, 1, 0.75, 1.1, 0
  a1 vco2 0.32, icps
  a2 vco2 0.22, icps * 1.0021
  a3 oscili 0.35, icps, giSine
  a4 oscili 0.18, icps * 2, giSine
  an noise 1, 0
  an reson an, icps * 2, 90, 2
  asig = a1 + a2 + a3 + a4 + an * 0.03
  asig butterlp asig, 2200 + 3600 * ivel * kenv
  asig pareq asig, 1900, 1.5, 1.2
  asig buthp asig, 200
  Out asig * kenv * (0.030 + 0.070 * ivel), k(0.68), k(0.62)
endin

instr 16 ; bagpipe: narrow reed pulse, steady pressure, no swell
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.018, 1, 1, 1, 0.045, 0
  kpress randi 0.0016, 2.2
  kfdep linseg 0, 0.2, 0, 0.3, 0.004, 1, 0.004
  kfing oscili kfdep, 4.7 + rnd(0.6), giSine
  kgrace expseg 1.06, 0.022, 1, 1, 1
  a1 vco2 0.6, icps * (1 + kpress) * kgrace * (1 + kfing), 2, 0.30
  a2 vco2 0.3, icps * (1.0015 - kpress) * kgrace * (1 + kfing), 0
  asrc = a1 + a2
  ab1 reson asrc, 950, 230, 1
  ab2 reson asrc, 1900, 380, 1
  ab3 reson asrc, 3100, 600, 1
  anoise noise 0.05, 0
  asig = asrc * 0.35 + ab1 * 0.40 + ab2 * 0.22 + ab3 * 0.08 + anoise
  asig butterlp asig, 3600
  asig buthp asig, 80
  Out asig * kenv * (0.060 + 0.100 * ivel), k(0.44), k(0.36)
endin

instr 17 ; heavy war drum kit: C great drum, D war snare, E iron/cymbal crash, F low tom, G mid tom, A wood/bone rim, B shaker, c sub boom
  inote notnum
  ivel veloc 0, 1
  ivel = ivel * (0.92 + rnd(0.16))
  xtratim 2.2
  krel release
  anoise noise 1, 0
  asig init 0
  kpan init 0.5
  ksend init 0.36
  if inote == 60 then ; massive great war drum / taiko
    ir = 0.985 + rnd(0.03)
    kf expseg 116 * ir, 0.045, 50 * ir, 0.9, 44 * ir
    a1 oscili 1.0, kf, giSine
    a2 oscili 0.42, kf * 1.59, giSine
    a3 oscili 0.22, kf * 2.18, giSine
    k1 expseg 1, 0.48, 0.05, 1.0, 0.0005
    k2 expseg 1, 0.16, 0.04, 0.8, 0.0005
    ksl expseg 1, 0.018, 0.01, 0.5, 0.0005
    kth expseg 1, 0.055, 0.02, 0.6, 0.0005
    abody butterbp anoise, 165, 140
    aslap butterbp anoise, 1150, 900
    aedge butterbp anoise, 2800, 1600
    asig = tanh((a1 * k1 * 1.15 + (a2 + a3) * k2 * 0.75 + abody * kth * 1.6 + aslap * ksl * 1.2 + aedge * ksl * 0.45 * ivel) * 1.35) * 0.46
    asig buthp asig, 34
    kpan = 0.48
    ksend = 0.38
  elseif inote == 62 then ; tight crisp war snare / field drum
    ir = 0.985 + rnd(0.03)
    kf expseg 225 * ir, 0.022, 158 * ir, 0.4, 150 * ir
    a1 oscili 0.75, kf, giSine
    a2 oscili 0.32, kf * 1.62, giSine
    k1 expseg 1, 0.085, 0.02, 0.4, 0.0005
    ksn expseg 1, 0.115, 0.03, 0.5, 0.0005
    kcr expseg 1, 0.012, 0.01, 0.3, 0.0005
    asn1 butterbp anoise, 2400, 2200
    asn2 butterhp anoise, 4200
    astick butterbp anoise, 1750, 1200
    asig = tanh(((a1 + a2) * k1 * 0.65 + (asn1 * 0.85 + asn2 * 0.45) * ksn + astick * kcr * 0.9) * 1.25) * 0.28
    asig buthp asig, 110
    asig butterlp asig, 8500
    kpan = 0.58
    ksend = 0.36
  elseif inote == 64 then ; dark war cymbal / iron clash
    k1 expseg 1, 0.75, 0.03, 1.2, 0.0005
    k2 expseg 1, 0.14, 0.02, 0.8, 0.0005
    a1 oscili 0.25, 860 * (0.98 + rnd(0.04)), giSine
    a2 oscili 0.25, 1290, giSine
    a3 oscili 0.22, 1875, giSine
    a4 oscili 0.18, 2690, giSine
    awash1 butterbp anoise, 3100, 2600
    awash2 butterhp anoise, 4800
    asig = ((a1 + a2 + a3 + a4) * k2 * 0.55 + (awash1 * 0.7 + awash2 * 0.55) * k1) * 0.22
    asig butterlp asig, 8200
    asig buthp asig, 450
    kpan = 0.66
    ksend = 0.48
  elseif inote == 65 then ; driving low war tom (tight and punchy for fast gallops)
    ir = 0.98 + rnd(0.04)
    kf expseg 158 * ir, 0.030, 80 * ir, 0.5, 74 * ir
    a1 oscili 1.0, kf, giSine
    a2 oscili 0.40, kf * 1.59, giSine
    a3 oscili 0.20, kf * 2.15, giSine
    k1 expseg 1, 0.24, 0.03, 0.6, 0.0005
    k2 expseg 1, 0.10, 0.03, 0.5, 0.0005
    ksl expseg 1, 0.015, 0.01, 0.4, 0.0005
    aslap butterbp anoise, 1450, 1200
    abody butterbp anoise, 210, 180
    asig = tanh((a1 * k1 + (a2 + a3) * k2 * 0.65 + abody * k2 * 0.9 + aslap * ksl * 1.05) * 1.3) * 0.36
    asig buthp asig, 48
    kpan = 0.42
    ksend = 0.32
  elseif inote == 67 then ; punchy mid war tom
    ir = 0.98 + rnd(0.04)
    kf expseg 212 * ir, 0.025, 118 * ir, 0.4, 110 * ir
    a1 oscili 1.0, kf, giSine
    a2 oscili 0.38, kf * 1.60, giSine
    k1 expseg 1, 0.17, 0.03, 0.5, 0.0005
    k2 expseg 1, 0.08, 0.02, 0.4, 0.0005
    ksl expseg 1, 0.012, 0.01, 0.3, 0.0005
    aslap butterbp anoise, 1950, 1500
    asig = tanh((a1 * k1 + a2 * k2 * 0.6 + aslap * ksl * 0.95) * 1.2) * 0.30
    asig buthp asig, 75
    kpan = 0.62
    ksend = 0.32
  elseif inote == 69 then ; dry wood/bone click (subtle dark texture, never piercing)
    ir = 0.94 + rnd(0.12)
    k1 expseg 1, 0.018, 0.01, 0.2, 0.0005
    a1 oscili 0.55, 760 * ir, giSine
    a2 oscili 0.35, 1380 * ir, giSine
    asn butterbp anoise, 2200, 1600
    asig = (a1 + a2 + asn * 0.85) * k1 * 0.18
    kpan = 0.28 + rnd(0.44)
    ksend = 0.30
  elseif inote == 71 then ; taut shaker / sand-brush pulse
    ksh expseg 0.05, 0.014, 1, 0.042, 0.04, 0.2, 0.0005
    ash butterbp anoise, 4600, 3200
    asig = ash * ksh * 0.11
    kpan = 0.34
    ksend = 0.22
  else ; c (72): deep sub-boom accent for section downbeats
    kf expseg 92, 0.06, 40, 1.2, 36
    a1 oscili 1.0, kf, giSine
    a2 oscili 0.35, kf * 1.58, giSine
    k1 expseg 1, 0.85, 0.04, 1.4, 0.0005
    ksl expseg 1, 0.028, 0.01, 0.6, 0.0005
    abody butterbp anoise, 120, 100
    aslap butterbp anoise, 780, 700
    asig = tanh((a1 * k1 * 1.2 + a2 * k1 * 0.5 + abody * ksl * 1.8 + aslap * ksl * 0.9) * 1.4) * 0.48
    asig buthp asig, 28
    kpan = 0.50
    ksend = 0.46
  endif
  Out asig * ivel, kpan, ksend
endin

instr 18 ; warm heroic horn section: rich brassy body, zero thin/piercing highs
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.055, 1, 0.18, 0.84, 2, 0.78, 0.16, 0
  kbr linseg 0.45, 0.09, 1.0, 0.35, 0.78, 2, 0.72
  kscoop expseg 0.98, 0.055, 1, 1, 1
  kvib oscili 0.0022, 4.7 + rnd(0.4), giSine
  k1 randi 0.0018, 3.9, 0.17
  k2 randi 0.0018, 4.4, 0.63
  kcps = icps * kscoop * (1 + kvib)
  a1 vco2 0.38, kcps * (1 + k1)
  a2 vco2 0.38, kcps * (1.0024 + k2)
  a3 vco2 0.34, kcps * (0.9977 - k1)
  afund oscili 0.42, kcps, giSine
  kcut = limit(380 + icps * 1.3 + 2100 * ivel * kbr * kenv, 420, 3200)
  aL butterlp a1 + a3 * 0.5 + afund * 0.5, kcut
  aR butterlp a2 + a3 * 0.5 + afund * 0.5, kcut
  aL butterlp aL, kcut * 1.15
  aR butterlp aR, kcut * 1.15
  aL pareq aL, 310, 1.32, 0.9
  aR pareq aR, 310, 1.32, 0.9
  aL pareq aL, 880, 0.80, 1.2
  aR pareq aR, 880, 0.80, 1.2
  aL buthp aL, 65
  aR buthp aR, 65
  iamp = 0.048 + 0.115 * ivel
  Out aL * kenv * iamp, k(0.32), k(0.46)
  Out aR * kenv * iamp, k(0.68), k(0.46)
endin

instr 19 ; driving battle strings: crisp bow attack for rhythmic ostinatos and surges
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.032, 1, 0.12, 0.76, 2, 0.72, 0.14, 0
  k1 randi 0.0028, 4.3, 0.13
  k2 randi 0.0028, 4.9, 0.41
  k3 randi 0.0028, 3.8, 0.67
  k4 randi 0.0028, 5.1, 0.89
  kv1 oscili 0.0026, 5.2 + rnd(0.4), giSine
  kv2 oscili 0.0026, 5.7 + rnd(0.4), giSine
  a1 vco2 0.26, icps * (1 + k1 + kv1)
  a2 vco2 0.26, icps * (1.0024 + k2 + kv2)
  a3 vco2 0.26, icps * (0.9977 + k3 + kv2)
  a4 vco2 0.26, icps * (1.0010 + k4 + kv1)
  an noise 1, 0
  kbite expseg 1, 0.035, 0.05, 0.5, 0.01
  abite butterbp an, 1900, 1500
  kcut = limit(680 + 2100 * ivel * kenv + icps * 0.8, 700, 3600)
  aL butterlp a1 + a3 + abite * kbite * 0.08, kcut
  aR butterlp a2 + a4 + abite * kbite * 0.08, kcut
  aL pareq aL, 230, 1.35, 1.0
  aR pareq aR, 230, 1.35, 1.0
  aL pareq aL, 640, 0.78, 1.1
  aR pareq aR, 640, 0.78, 1.1
  aL buthp aL, 70
  aR buthp aR, 70
  iamp = 0.042 + 0.095 * ivel
  Out aL * kenv * iamp, k(0.22), k(0.42)
  Out aR * kenv * iamp, k(0.78), k(0.42)
endin

instr 20 ; warm fierce fiddle/viola: woody solo bow without piercing harshness
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.026, 1, 0.09, 0.82, 1, 0.80, 0.09, 0
  kvdep linseg 0, 0.14, 0, 0.22, 1, 1, 1
  kvib oscili 0.0052 * kvdep, 5.6 + rnd(0.4), giSine
  kdrift randi 0.0014, 6.5
  kscoop expseg 0.988, 0.035, 1, 1, 1
  kcps = icps * (1 + kvib + kdrift) * kscoop
  a1 vco2 0.62, kcps
  afund oscili 0.32, kcps, giSine
  an noise 1, 0
  kbite expseg 1, 0.04, 0.08, 1, 0.05
  an butterbp an, 2200, 1800
  asrc = a1 + afund + an * kbite * 0.08
  ab1 reson asrc, 275, 95, 1
  ab2 reson asrc, 520, 160, 1
  ab3 reson asrc, 1180, 420, 1
  asig = asrc * 0.30 + ab1 * 0.28 + ab2 * 0.26 + ab3 * 0.16
  kcut = limit(1600 + 1850 * ivel, 1600, 3400)
  asig butterlp asig, kcut
  asig butterlp asig, kcut * 1.15
  asig pareq asig, 720, 0.82, 1.1
  asig buthp asig, 150
  Out asig * kenv * (0.085 + 0.185 * ivel), k(0.60), k(0.38)
endin

instr 21 ; deep dark bronze bell: heavy hum and minor third, warm rolled-off shimmer
  icps = cpsmidi()
  ivel veloc 0, 1
  xtratim 3.6
  krel release
  kdamp linsegr 1, 1, 1, 3.6, 0
  iring = limit(5.2 * (300 / icps) ^ 0.35, 2.2, 6.5)
  kh expseg 0.95, iring, 0.02, 2, 0.001
  kp expseg 1.0, iring * 0.72, 0.01, 2, 0.001
  kt expseg 0.85, iring * 0.48, 0.01, 2, 0.001
  kn expseg 0.75, iring * 0.22, 0.01, 2, 0.001
  ku expseg 0.55, iring * 0.08, 0.01, 2, 0.001
  a0 oscili kh * 0.80, icps * 0.5, giSine
  a1 oscili kp * 0.62, icps, giSine
  a1b oscili kp * 0.35, icps * 1.0022, giSine
  a2 oscili kt * 0.36, icps * 1.19, giSine
  a3 oscili kn * 0.28, icps * 1.5, giSine
  a4 oscili kp * 0.42, icps * 2.0, giSine
  a5 oscili ku * 0.24, icps * 2.52, giSine
  a6 oscili ku * 0.16, icps * 2.99, giSine
  an noise 1, 0
  an butterbp an, 1900, 1600
  kn2 expseg 1, 0.022, 0.001, 1, 0.0005
  asig = a0 + a1 + a1b + a2 + a3 + a4 + a5 + a6 + an * kn2 * 0.35
  asig butterlp asig, 3100
  katt linseg 0, 0.003, 1, 1, 1
  Out asig * katt * kdamp * (0.045 + 0.145 * ivel), k(0.60), k(0.58)
endin

instr 22 ; dark wooden hurdy-gurdy / bowed drone-lead: haunting, reedy, never harsh
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.045, 1, 1, 1, 0.12, 0
  kwheel oscili 0.08, 2.7 + rnd(0.25), giSine
  kdrift randi 0.0018, 4.5
  a1 vco2 0.48, icps * (1 + kdrift)
  a2 vco2 0.34, icps * (1.0026 - kdrift)
  afund oscili 0.35, icps, giSine
  asrc = a1 + a2 + afund
  ab1 reson asrc, 360, 125, 1
  ab2 reson asrc, 860, 220, 1
  ab3 reson asrc, 1650, 460, 1
  asig = asrc * 0.28 + ab1 * 0.38 + ab2 * 0.30 + ab3 * 0.18
  kbuzz expseg 1, 0.11, 0.10, 2, 0.04
  abuzz butterbp tanh(asrc * 3.2), 1850, 1200
  asig = asig + abuzz * kbuzz * ivel * ivel * 0.10
  asig butterlp asig, 2850
  asig buthp asig, 85
  Out asig * (1 + kwheel) * kenv * (0.075 + 0.155 * ivel), k(0.40), k(0.38)
endin

instr 23 ; dark bowed glass / eerie harmonic: mysterious shimmer with zero piercing highs
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.38, 1, 2, 0.82, 0.7, 0
  kbend oscili 0.0045, 0.34 + rnd(0.18), giSine, rnd(1)
  krub randi 0.28, 14
  kcps = icps * (1 + kbend)
  a1 oscili 1.0, kcps, giSine
  a2 oscili 0.55, kcps * 1.009, giSine
  a3 oscili 0.24, kcps * 2.76, giSine
  an noise 1, 0
  an butterbp an, limit(kcps * 2.0, 400, 2200), 180
  asig = (a1 + a2 + a3 * kenv * 0.55) * (1 + krub * 0.25) + an * 0.08
  asig butterlp asig, 2300
  Out asig * kenv * (0.025 + 0.055 * ivel), k(0.30 + rnd(0.40)), k(0.75)
endin

instr 24 ; distant church pipe organ: hollow principals, 16' weight, soft chiff, far back in a cold nave
  icps = cpsmidi()
  ivel veloc 0, 1
  kenv linsegr 0, 0.18, 1, 2, 0.94, 0.48, 0
  kchiff expseg 1, 0.045, 0.01, 1, 0.001
  a1 oscili 0.68, icps * 0.5, giSine ; 16' subbass depth
  a2 oscili 1.00, icps, giSine ; 8' principal fundamental
  a2b oscili 0.52, icps * 1.0021, giSine ; subtle second rank beating
  a3 oscili 0.54, icps * 2.0, giSine ; 4' octave
  a4 oscili 0.30, icps * 3.0, giSine ; 2-2/3' nazard / fifth color
  a5 oscili 0.18, icps * 4.0, giSine ; 2' super-octave
  a6 oscili 0.09, icps * 5.0, giSine
  an noise 1, 0
  achiff butterbp an, limit(icps * 2.0, 300, 1800), 240
  asig = a1 + a2 + a2b + a3 + a4 + a5 + a6 + achiff * kchiff * 0.18
  asig butterlp asig, 880 + 620 * ivel
  asig buthp asig, 55
  iamp = 0.016 + 0.032 * ivel
  Out asig * kenv * iamp, k(0.36), k(0.92)
  Out asig * kenv * iamp * 0.88, k(0.64), k(0.92)
endin

instr 25 ; earthy hand drums & clockwork ticking: C hand drum bass, D hand drum slap, E clock tick, F clock tock, G hollow wood block, A seed shaker, c giant stomp
  inote notnum
  ivel veloc 0, 1
  ivel = ivel * (0.93 + rnd(0.14))
  xtratim 1.4
  krel release
  anoise noise 1, 0
  asig init 0
  kpan init 0.5
  ksend init 0.28
  if inote == 60 then ; C: warm earthy goatskin hand drum bass (djembe / frame drum palm tone)
    ir = 0.985 + rnd(0.03)
    kf expseg 155 * ir, 0.030, 84 * ir, 0.6, 78 * ir
    a1 oscili 1.0, kf, giSine
    a2 oscili 0.46, kf * 1.58, giSine
    a3 oscili 0.20, kf * 2.16, giSine
    k1 expseg 1, 0.34, 0.04, 0.7, 0.0005
    k2 expseg 1, 0.12, 0.03, 0.5, 0.0005
    ksl expseg 1, 0.015, 0.01, 0.3, 0.0005
    apalm butterbp anoise, 720, 760
    asig = tanh((a1 * k1 + (a2 + a3) * k2 * 0.68 + apalm * ksl * 0.95) * 1.32) * 0.54
    asig buthp asig, 42
    kpan = 0.45
    ksend = 0.30
  elseif inote == 62 then ; D: crisp taut hand-drum rim slap (doum-tek)
    ir = 0.98 + rnd(0.04)
    kf expseg 290 * ir, 0.016, 195 * ir, 0.25, 188 * ir
    a1 oscili 0.85, kf, giSine
    a2 oscili 0.48, kf * 1.62, giSine
    k1 expseg 1, 0.078, 0.02, 0.3, 0.0005
    ksl expseg 1, 0.024, 0.01, 0.3, 0.0005
    aslap butterbp anoise, 2150, 1850
    asig = ((a1 + a2) * k1 * 0.75 + aslap * ksl * 0.85) * 0.40
    asig buthp asig, 120
    kpan = 0.57
    ksend = 0.28
  elseif inote == 64 then ; E: crisp brass clockwork escapement TICK
    ir = 0.992 + rnd(0.016)
    k1 expseg 1, 0.012, 0.01, 0.12, 0.0005
    k2 expseg 1, 0.005, 0.01, 0.08, 0.0005
    a1 oscili 0.68, 2240 * ir, giSine
    a2 oscili 0.52, 3980 * ir, giSine
    a3 oscili 0.30, 5650 * ir, giSine
    aclk butterbp anoise, 3600, 2600
    asig = ((a1 + a2 + a3) * k1 * 0.65 + aclk * k2 * 0.75) * 0.22
    kpan = 0.64
    ksend = 0.22
  elseif inote == 65 then ; F: crisp brass clockwork escapement TOCK (slightly lower, alternating)
    ir = 0.992 + rnd(0.016)
    k1 expseg 1, 0.014, 0.01, 0.14, 0.0005
    k2 expseg 1, 0.006, 0.01, 0.08, 0.0005
    a1 oscili 0.72, 1640 * ir, giSine
    a2 oscili 0.48, 2890 * ir, giSine
    a3 oscili 0.26, 4320 * ir, giSine
    aclk butterbp anoise, 2700, 2000
    asig = ((a1 + a2 + a3) * k1 * 0.68 + aclk * k2 * 0.72) * 0.21
    kpan = 0.38
    ksend = 0.22
  elseif inote == 67 then ; G: hollow wooden mushroom/forest log-drum tap
    ir = 0.97 + rnd(0.06)
    k1 expseg 1, 0.042, 0.02, 0.25, 0.0005
    a1 oscili 0.85, 420 * ir, giSine
    a2 oscili 0.45, 760 * ir, giSine
    a3 oscili 0.22, 1290 * ir, giSine
    aclk butterbp anoise, 1200, 900
    asig = ((a1 + a2 + a3) * k1 * 0.75 + aclk * k1 * 0.35) * 0.26
    kpan = 0.34
    ksend = 0.26
  elseif inote == 69 then ; A: dry earthy seed-pod shaker
    ksh expseg 0.05, 0.014, 1, 0.048, 0.04, 0.2, 0.0005
    ash butterbp anoise, 4200, 2800
    asig = ash * ksh * 0.12
    kpan = 0.70
    ksend = 0.20
  else ; c (72): deep giant earth-drum stomp
    kf expseg 98, 0.055, 42, 1.0, 38
    a1 oscili 1.0, kf, giSine
    a2 oscili 0.36, kf * 1.58, giSine
    k1 expseg 1, 0.70, 0.04, 1.2, 0.0005
    ksl expseg 1, 0.024, 0.01, 0.5, 0.0005
    abody butterbp anoise, 130, 110
    aslap butterbp anoise, 780, 680
    asig = tanh((a1 * k1 * 1.2 + a2 * k1 * 0.5 + abody * ksl * 1.5 + aslap * ksl * 0.8) * 1.35) * 0.46
    asig buthp asig, 30
    kpan = 0.50
    ksend = 0.40
  endif
  Out asig * ivel, kpan, ksend
endin

instr 99 ; the hall, and a gentle limit on peaks
  aL, aR reverbsc gaSendL, gaSendR, 0.84, 8200
  aL buthp aL, 130
  aR buthp aR, 130
  aoL = gaL + aL * 0.55
  aoR = gaR + aR * 0.55
  outs tanh(aoL * p4), tanh(aoR * p4)
  clear gaL, gaR, gaSendL, gaSendR
endin
