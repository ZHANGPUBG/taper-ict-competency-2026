# -*- coding: utf-8 -*-
"""删题后 CFA：MAR 去掉 MAR6、MAR8（载荷<0.5），从 8 题减到 6 题
同时补算 MAR 6 题的 Cronbach α，供论文"题项筛选"段落填数。
"""
import pandas as pd, numpy as np
from semopy import Model, calc_stats

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

# ---- 重命名 ----
groups = [('MAR',8),('TEACH',4),('VAL',6),('MOT',4),('ENG',6),
          ('IC',4),('CT',8),('DL',4),('IR',4)]
names = [f'{f}{j}' for f,k in groups for j in range(1,k+1)]
d = data[item].rename(columns=dict(zip(item, names)))

# ---- MAR 只保留 6 题（删 MAR6、MAR8）----
mar_keep = ['MAR1','MAR2','MAR3','MAR4','MAR5','MAR7']
mar_drop = ['MAR6','MAR8']
print('MAR 删除题:', mar_drop, '| 保留题:', mar_keep)

# ---- 先算 MAR 删题前后的 Cronbach α ----
def cronbach(df):
    k = df.shape[1]
    var_sum = df.var(axis=0, ddof=1).sum()
    var_total = df.sum(axis=1).var(ddof=1)
    return (k/(k-1)) * (1 - var_sum/var_total)

mar_all = d[['MAR1','MAR2','MAR3','MAR4','MAR5','MAR6','MAR7','MAR8']]
mar_new = d[mar_keep]
print('\nMAR 量表 Cronbach α：删题前(8题)=%.3f | 删题后(6题)=%.3f'
      % (cronbach(mar_all), cronbach(mar_new)))

# ---- CFA 模型（MAR 只用 6 题）----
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
"""
model = Model(desc)
model.fit(data=d)

s = calc_stats(model).T
print('\n' + '='*70)
print('删题后拟合指标（关键项）')
for k in ['CFI','TLI','RMSEA','chi2','DoF','GFI','AGFI','NFI','SRMR']:
    if k in s.index:
        print(f'  {k:8s} = {s.loc[k, "Value"]}')

# ---- 载荷 ----
est = model.inspect(mode='list', std_est=True)
meas = est[est['op'] == '~'].copy()
meas = meas[['lval','rval','Est. Std']].rename(columns={'lval':'题目','rval':'因子','Est. Std':'载荷'})
meas['载荷'] = meas['载荷'].astype(float).round(3)
print('\n' + '='*70)
print('MAR 6 题的标准化载荷（删题后）')
print(meas[meas['因子']=='MAR'].to_string(index=False))

# ---- AVE / CR（全 9 因子）----
loads = dict(zip(meas['题目'], meas['载荷'].astype(float)))
print('\n' + '='*70)
print('AVE / CR（删题后）')
final_items = {
    'MAR': ['MAR1','MAR2','MAR3','MAR4','MAR5','MAR7'],
    'TEACH': ['TEACH1','TEACH2','TEACH3','TEACH4'],
    'VAL': ['VAL1','VAL2','VAL3','VAL4','VAL5','VAL6'],
    'MOT': ['MOT1','MOT2','MOT3','MOT4'],
    'ENG': ['ENG1','ENG2','ENG3','ENG4','ENG5','ENG6'],
    'IC': ['IC1','IC2','IC3','IC4'],
    'CT': ['CT1','CT2','CT3','CT4','CT5','CT6','CT7','CT8'],
    'DL': ['DL1','DL2','DL3','DL4'],
    'IR': ['IR1','IR2','IR3','IR4'],
}
ave_cr = {}
for f, fs in final_items.items():
    lam = np.array([loads[v] for v in fs])
    k = len(fs)
    AVE = (lam**2).sum() / k
    CR = lam.sum()**2 / (lam.sum()**2 + (1 - lam**2).sum())
    ave_cr[f] = (AVE, CR)
    print(f'  {f:6s}  题数{k:2d}  AVE={AVE:.3f}  CR={CR:.3f}')

# ---- 区分效度（删题后）----
print('\n' + '='*70)
print('区分效度（删题后）：对角线=√AVE')
fac_names = [g[0] for g in groups]
corr = pd.DataFrame(np.eye(len(fac_names)), index=fac_names, columns=fac_names)
for _, r in est[est['op']=='~~'].iterrows():
    a, b = r['lval'], r['rval']
    if a in fac_names and b in fac_names and a != b:
        corr.loc[a,b] = corr.loc[b,a] = round(float(r['Est. Std']),3)
for f in fac_names:
    corr.loc[f,f] = round(np.sqrt(ave_cr[f][0]),3)
print(corr.to_string())

violations = []
for a in fac_names:
    for b in fac_names:
        if a < b:
            r = abs(corr.loc[a,b])
            if r > corr.loc[a,a] or r > corr.loc[b,b]:
                violations.append((a,b,round(r,3)))
print('\n区分效度仍存在问题对:', violations if violations else '无')

# ---- 保存 ----
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/CFA_删题后_结果.xlsx'
with pd.ExcelWriter(out) as w:
    s.to_excel(w, sheet_name='拟合指标')
    meas.to_excel(w, sheet_name='因子载荷')
    pd.DataFrame([{'因子':f,'AVE':v[0],'CR':v[1]} for f,v in ave_cr.items()]).to_excel(w, sheet_name='AVE_CR')
    corr.to_excel(w, sheet_name='区分效度')
print('\n已保存 →', out)
