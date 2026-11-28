# -*- coding: utf-8 -*-
"""结构模型 SEM：链式中介 + 直接路径，检验 H1a–H7
结构（回归路径）：
  VAL  ~ MAR + TEACH       # H1a(负) / H1b(正)
  MOT  ~ VAL               # H2
  ENG  ~ MOT               # H3
  COMP ~ ENG + MAR + TEACH # H4(ENG->素养) / H6(MAR->素养) / H7(TEACH->素养)
素养用二阶因子 COMP。MAR 用删题后 6 题。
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
VAL ~ MAR + TEACH
MOT ~ VAL
ENG ~ MOT
COMP ~ ENG + MAR + TEACH
"""

model = Model(desc)
model.fit(data=d)

s = calc_stats(model).T
print('='*70)
print('结构模型拟合指标')
for k in ['CFI','TLI','RMSEA','chi2','DoF','GFI','AGFI','NFI','SRMR']:
    if k in s.index:
        print(f'  {k:8s} = {s.loc[k, "Value"]}')

est = model.inspect(mode='list', std_est=True)

# ---- 结构路径（回归）：结果变量是 VAL/MOT/ENG/COMP，预测变量是潜因子 ----
pred = ['MAR','TEACH','VAL','MOT','ENG']
outcome = ['VAL','MOT','ENG','COMP']
struc = est[(est['op'] == '~') & (est['lval'].isin(outcome))].copy()
struc = struc[['lval','rval','Estimate','Est. Std','z-value','p-value']].rename(
    columns={'lval':'结果变量','rval':'预测变量','Estimate':'非标准B','Est. Std':'标准β','z-value':'z','p-value':'p'})
struc[['非标准B','标准β']] = struc[['非标准B','标准β']].astype(float).round(3)
struc['z'] = struc['z'].astype(float).round(2)
struc['p'] = struc['p'].astype(float)

print('\n' + '='*70)
print('结构路径系数（标准化 β + 显著性）')
print('-'*70)
hyp_map = {
    ('VAL','MAR'):'H1a 边缘化→价值感(负)',
    ('VAL','TEACH'):'H1b 教师支持→价值感(正)',
    ('MOT','VAL'):'H2 价值感→动机',
    ('ENG','MOT'):'H3 动机→投入',
    ('COMP','ENG'):'H4 投入→素养',
    ('COMP','MAR'):'H6 边缘化→素养(直接)',
    ('COMP','TEACH'):'H7 教师支持→素养(直接)',
}
for _, r in struc.iterrows():
    key = (r['结果变量'], r['预测变量'])
    label = hyp_map.get(key, '')
    sig = '***' if r['p'] < 0.001 else ('**' if r['p'] < 0.01 else ('*' if r['p'] < 0.05 else 'ns'))
    print(f"  {r['预测变量']:6s} -> {r['结果变量']:5s}  β={r['标准β']:7.3f}  B={r['非标准B']:7.3f}  z={r['z']:7.2f}  p={r['p']:.3f} {sig:4s}  {label}")

# ---- 保存 ----
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/SEM_结构模型_结果.xlsx'
with pd.ExcelWriter(out) as w:
    s.to_excel(w, sheet_name='拟合指标')
    struc.to_excel(w, sheet_name='结构路径')
print('\n已保存 →', out)
