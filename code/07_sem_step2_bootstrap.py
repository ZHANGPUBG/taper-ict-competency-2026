# -*- coding: utf-8 -*-
"""链式中介间接效应 + Bootstrap 5000（H5 核心）
用合成变量（量表均值）做链式中介回归，Bootstrap 有放回抽样 5000 次，
估计各间接效应的 95% 置信区间（百分位法）。置信区间不含 0 即显著。

链式：VAL ~ MAR+TEACH;  MOT ~ VAL;  ENG ~ MOT;  COMP ~ ENG+MAR+TEACH
核心间接效应 = MAR->VAL * VAL->MOT * MOT->ENG * ENG->COMP（MAR 完整链）
             = TEACH->VAL * ...（TEACH 完整链，对照）
"""
import pandas as pd, numpy as np

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
data[item] = data[item].apply(pd.to_numeric, errors='coerce')
n = len(data)

# ---- 合成变量（MAR 用删题后 6 题：item[0..4] + item[6]，即去掉 MAR6=item[5]、MAR8=item[7]）----
MAR   = data[item[0:5] + [item[6]]].mean(axis=1).values
TEACH = data[item[8:12]].mean(axis=1).values
VAL   = data[item[12:18]].mean(axis=1).values
MOT   = data[item[18:22]].mean(axis=1).values
ENG   = data[item[22:28]].mean(axis=1).values
COMP  = data[item[28:48]].mean(axis=1).values   # 素养 20 题均值

def ols(y, X):
    """最小二乘回归，返回系数（含截距）。X: (n, k) 数组"""
    X1 = np.column_stack([np.ones(len(y)), X])
    return np.linalg.lstsq(X1, y, rcond=None)[0]

def chain_coef(MAR, TEACH, VAL, MOT, ENG, COMP):
    """跑 4 个回归，返回关键系数"""
    b1 = ols(VAL, np.column_stack([MAR, TEACH]))   # VAL ~ MAR + TEACH
    a_mar, a_teach = b1[1], b1[2]
    b = ols(MOT, VAL.reshape(-1,1))[1]             # MOT ~ VAL
    c = ols(ENG, MOT.reshape(-1,1))[1]             # ENG ~ MOT
    b4 = ols(COMP, np.column_stack([ENG, MAR, TEACH]))  # COMP ~ ENG+MAR+TEACH
    d_eng, d_mar, d_teach = b4[1], b4[2], b4[3]
    return a_mar, a_teach, b, c, d_eng, d_mar, d_teach

# ---- 点估计（全样本）----
a_mar, a_teach, b, c, d_eng, d_mar, d_teach = chain_coef(MAR, TEACH, VAL, MOT, ENG, COMP)
ind_mar   = a_mar * b * c * d_eng     # MAR 完整链间接
ind_teach = a_teach * b * c * d_eng   # TEACH 完整链间接

print('='*70)
print('链式中介回归系数（合成变量 OLS，与 SEM 对照）')
print(f'  MAR->VAL   = {a_mar:.3f}')
print(f'  TEACH->VAL = {a_teach:.3f}')
print(f'  VAL->MOT   = {b:.3f}')
print(f'  MOT->ENG   = {c:.3f}')
print(f'  ENG->COMP  = {d_eng:.3f}')
print(f'  MAR->COMP 直接 = {d_mar:.3f}')
print(f'  TEACH->COMP 直接 = {d_teach:.3f}')
print(f'\n  间接效应点估计：')
print(f'  MAR 完整链 (MAR->VAL->MOT->ENG->COMP) = {ind_mar:.4f}')
print(f'  TEACH 完整链 (TEACH->VAL->MOT->ENG->COMP) = {ind_teach:.4f}')

# ---- Bootstrap 5000 ----
rng = np.random.default_rng(42)
B = 5000
boot_mar = np.empty(B)
boot_teach = np.empty(B)
for i in range(B):
    idx = rng.integers(0, n, n)
    am, at, bb, cc, de, dm, dt = chain_coef(
        MAR[idx], TEACH[idx], VAL[idx], MOT[idx], ENG[idx], COMP[idx])
    boot_mar[i] = am * bb * cc * de
    boot_teach[i] = at * bb * cc * de

def ci(x):
    lo, hi = np.percentile(x, [2.5, 97.5])
    return lo, hi

print('\n' + '='*70)
print(f'Bootstrap {B} 次，95% 置信区间（百分位法，不含 0 即显著）')
print('-'*70)
for name, pt, arr in [('MAR 完整链间接', ind_mar, boot_mar),
                      ('TEACH 完整链间接', ind_teach, boot_teach)]:
    lo, hi = ci(arr)
    sig = '显著(不含0)' if (lo > 0 or hi < 0) else '不显著(含0)'
    print(f'  {name:24s}  估计={pt:7.4f}  95%CI=[{lo:7.4f}, {hi:7.4f}]  {sig}')

# 保存 Bootstrap 分布
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/链式中介_Bootstrap结果.xlsx'
pd.DataFrame({'MAR_完整链间接': boot_mar, 'TEACH_完整链间接': boot_teach}).to_excel(out, index=False)
print('\n已保存 →', out)
