# -*- coding: utf-8 -*-
"""二阶 CFA：素养四维(IC/CT/DL/IR) 合成高阶"素养(COMP)"
完整测量模型：5 个一阶前因(MAR/TEACH/VAL/MOT/ENG) + 素养二阶因子(COMP)
MAR 用删题后的 6 题。二阶载荷：COMP =~ IC+CT+DL+IR，即 IC~COMP 等。
"""
import pandas as pd, numpy as np
from semopy import Model, calc_stats

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

groups = [('MAR',8),('TEACH',4),('VAL',6),('MOT',4),('ENG',6),
          ('IC',4),('CT',8),('DL',4),('IR',4)]
names = [f'{f}{j}' for f,k in groups for j in range(1,k+1)]
d = data[item].rename(columns=dict(zip(item, names)))

desc = """
MAR =~ MAR1 + MAR2 + MAR3 + MAR4 + MAR5 + MAR7
TEACH =~ TEACH1 + TEACH2 + TEACH3 + TEACH4
VAL =~ VAL1 + VAL2 + VAL3 + VAL4 + VAL5 + VAL6
MOT =~ MOT1 + MOT2 + MOT3 + MOT4
ENG =~ ENG1 + ENG2 + ENG3 + ENG4 + ENG5 + ENG6
IC =~ IC1 + IC2 + IC3 + IC4
CT =~ CT1 + CT2 + CT3 + CT4 + CT5 + CT6 + CT7 + CT8
DL =~ DL1 + DL2 + DL3 + DL4
IR =~ IR1 + IR2 + IR3 + IR4
COMP =~ IC + CT + DL + IR
"""

model = Model(desc)
model.fit(data=d)

s = calc_stats(model).T
print('='*70)
print('二阶 CFA 拟合指标')
for k in ['CFI','TLI','RMSEA','chi2','DoF','GFI','AGFI','NFI','SRMR']:
    if k in s.index:
        print(f'  {k:8s} = {s.loc[k, "Value"]}')

est = model.inspect(mode='list', std_est=True)

# ---- 二阶载荷（素养 COMP -> 四维）----
second = est[(est['op'] == '~') & (est['rval'] == 'COMP')].copy()
second = second[['lval','Est. Std']].rename(columns={'lval':'一阶因子','Est. Std':'二阶载荷'})
second['二阶载荷'] = second['二阶载荷'].astype(float).round(3)
print('\n' + '='*70)
print('二阶载荷（素养总 -> 四个维度，>0.5 好，表示该维被"素养"统领）')
print(second.to_string(index=False))

# ---- 一阶载荷（素养四维的题目载荷，删题后 MAR 用 6 题）----
meas = est[est['op'] == '~'].copy()
meas = meas[['lval','rval','Est. Std']].rename(columns={'lval':'题目','rval':'因子','Est. Std':'载荷'})
meas['载荷'] = meas['载荷'].astype(float).round(3)
low = meas[(meas['载荷'] < 0.5)]
print('\n' + '='*70)
print('一阶载荷中仍 <0.5 的题：')
print(low.to_string(index=False) if len(low) else '  无（全部 >=0.5）')

# ---- 保存 ----
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/CFA_二阶_结果.xlsx'
with pd.ExcelWriter(out) as w:
    s.to_excel(w, sheet_name='拟合指标')
    second.to_excel(w, sheet_name='二阶载荷')
    meas.to_excel(w, sheet_name='一阶载荷')
print('\n已保存 →', out)
