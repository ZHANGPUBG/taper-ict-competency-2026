# -*- coding: utf-8 -*-
"""一阶 CFA（验证性因子分析）：验证 48 题归 9 因子 + 收敛/区分效度
semopy 2.x 用法：Model -> fit(data) -> calc_stats / inspect(mode='list', std_est=True)
标准化载荷在 Est. Std 列；测量项 op='~' 中 lval=题目, rval=因子。
"""
import pandas as pd, numpy as np
from semopy import Model, calc_stats

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
assert len(item) == 48, len(item)
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

miss = data[item].isna().sum().sum()
print('缺失值总数:', miss, '| 样本 n =', len(data))
if miss > 0:
    data = data.dropna(subset=item)

# ---- 重命名短名 ----
groups = [('MAR',8),('TEACH',4),('VAL',6),('MOT',4),('ENG',6),
          ('IC',4),('CT',8),('DL',4),('IR',4)]
names = [f'{f}{j}' for f,k in groups for j in range(1,k+1)]
d = data[item].rename(columns=dict(zip(item, names)))

desc = """
MAR =~ MAR1 + MAR2 + MAR3 + MAR4 + MAR5 + MAR6 + MAR7 + MAR8
TEACH =~ TEACH1 + TEACH2 + TEACH3 + TEACH4
VAL =~ VAL1 + VAL2 + VAL3 + VAL4 + VAL5 + VAL6
MOT =~ MOT1 + MOT2 + MOT3 + MOT4
ENG =~ ENG1 + ENG2 + ENG3 + ENG4 + ENG5 + ENG6
IC =~ IC1 + IC2 + IC3 + IC4
CT =~ CT1 + CT2 + CT3 + CT4 + CT5 + CT6 + CT7 + CT8
DL =~ DL1 + DL2 + DL3 + DL4
IR =~ IR1 + IR2 + IR3 + IR4
"""

model = Model(desc)
model.fit(data=d)

# ---- 拟合指标 ----
s = calc_stats(model).T
print('\n' + '='*70)
print('拟合指标（完整）')
print(s.to_string())
# 只挑关键的几项
key = ['CFI','TLI','RMSEA','chi2','DoF','GFI','AGFI','NFI']
print('\n' + '='*70)
print('关键拟合指标')
for k in key:
    if k in s.index:
        print(f'  {k:8s} = {s.loc[k, "Value"]}')

# ---- 参数估计 ----
est = model.inspect(mode='list', std_est=True)

# 测量载荷：op='~'，lval=题目，rval=因子
meas = est[est['op'] == '~'].copy()
meas = meas[['lval','rval','Est. Std']].rename(columns={'lval':'题目','rval':'因子','Est. Std':'标准载荷'})
meas['标准载荷'] = meas['标准载荷'].astype(float).round(3)

print('\n' + '='*70)
print('标准化因子载荷（>0.5 合格，>0.7 好；标 * 的是 <0.5 的题）')
rows = []
for _, r in meas.iterrows():
    flag = '  *偏低' if r['标准载荷'] < 0.5 else ''
    rows.append(f"  {r['题目']:8s} -> {r['因子']:6s}  {r['标准载荷']:.3f}{flag}")
print('\n'.join(rows))

# ---- AVE / CR ----
print('\n' + '='*70)
print('收敛效度 AVE（>0.5）与组合信度 CR（>0.7）')
loads = dict(zip(meas['题目'], meas['标准载荷'].astype(float)))
print('-'*70)
ave_cr = {}
for f,k in groups:
    fs = [f'{f}{j}' for j in range(1,k+1)]
    lam = np.array([loads[v] for v in fs])
    AVE = (lam**2).sum() / k
    CR = lam.sum()**2 / (lam.sum()**2 + (1 - lam**2).sum())
    ave_cr[f] = (AVE, CR)
    print(f'  {f:6s}  题数{k:2d}  AVE={AVE:.3f}  CR={CR:.3f}')

# ---- 区分效度 ----
print('\n' + '='*70)
print('区分效度：对角线=√AVE，非对角线=因子相关')
print('规则：对角线 > 同行/同列其它数，才证明"不同的事"')
print('-'*70)
fac_names = [f for f,k in groups]
corr = pd.DataFrame(np.eye(len(fac_names)), index=fac_names, columns=fac_names)
fac_cov = est[(est['op'] == '~~')].copy()
for _, r in fac_cov.iterrows():
    a, b = r['lval'], r['rval']
    if a in fac_names and b in fac_names and a != b:
        corr.loc[a, b] = corr.loc[b, a] = round(float(r['Est. Std']), 3)
for f in fac_names:
    corr.loc[f, f] = round(np.sqrt(ave_cr[f][0]), 3)
print(corr.to_string())

# 区分效度判定
print('\n区分效度检查（相关是否超过某因子的 √AVE）:')
violations = []
for a in fac_names:
    for b in fac_names:
        if a < b:
            r = abs(corr.loc[a, b])
            if r > corr.loc[a, a] or r > corr.loc[b, b]:
                violations.append((a, b, round(r,3)))
print('  存在问题的因子对:', violations if violations else '无（全部通过）')

# ---- 保存 ----
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/CFA_一阶_结果.xlsx'
with pd.ExcelWriter(out) as w:
    s.to_excel(w, sheet_name='拟合指标')
    meas.to_excel(w, sheet_name='因子载荷')
    pd.DataFrame([{'因子':f,'AVE':v[0],'CR':v[1]} for f,v in ave_cr.items()]).to_excel(w, sheet_name='AVE_CR')
    corr.to_excel(w, sheet_name='区分效度')
print('\n已保存 →', out)
