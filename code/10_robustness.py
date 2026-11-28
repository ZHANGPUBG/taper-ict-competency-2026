# -*- coding: utf-8 -*-
"""稳健性检验：把 性别/年级/比赛经历 3 个控制变量加进链式中介回归，
看 7 条核心路径的系数与显著性是否稳定。
编码：性别男=1(1男2女)、年级八年级=1(1七2八)、比赛参加=1(1是2否)。
"""
import pandas as pd, numpy as np
from scipy import stats

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
data[item] = data[item].apply(pd.to_numeric, errors='coerce')
n = len(data)

# 合成变量
MAR   = data[item[0:5] + [item[6]]].mean(axis=1).values
TEACH = data[item[8:12]].mean(axis=1).values
VAL   = data[item[12:18]].mean(axis=1).values
MOT   = data[item[18:22]].mean(axis=1).values
ENG   = data[item[22:28]].mean(axis=1).values
COMP  = data[item[28:48]].mean(axis=1).values

# 控制变量
SEX   = (data[data.columns[6]] == 1).astype(float).values  # 男=1
GRADE = (data[data.columns[7]] == 2).astype(float).values  # 八年级=1
RACE  = (data[data.columns[8]] == 1).astype(float).values  # 参加过比赛=1
C = np.column_stack([SEX, GRADE, RACE])

def ols_full(y, X):
    X1 = np.column_stack([np.ones(len(y)), X])
    beta = np.linalg.lstsq(X1, y, rcond=None)[0]
    resid = y - X1 @ beta
    dof = X1.shape[0] - X1.shape[1]
    sigma2 = (resid @ resid) / dof
    cov = sigma2 * np.linalg.inv(X1.T @ X1)
    se = np.sqrt(np.diag(cov))
    t = beta / se
    p = 2 * (1 - stats.t.cdf(np.abs(t), dof))
    return beta, p

def run_chain(use_ctrl):
    """跑链式中介回归，返回 7 条核心路径的 (系数, p)"""
    def X_of(*cols):
        arr = np.column_stack(cols)
        return np.column_stack([arr, C]) if use_ctrl else arr
    # VAL ~ MAR + TEACH
    b1, p1 = ols_full(VAL, X_of(MAR, TEACH))
    a_mar, a_teach = b1[1], b1[2]
    pa_mar, pa_teach = p1[1], p1[2]
    # MOT ~ VAL
    b2, p2 = ols_full(MOT, X_of(VAL))
    b, pb = b2[1], p2[1]
    # ENG ~ MOT
    b3, p3 = ols_full(ENG, X_of(MOT))
    c, pc = b3[1], p3[1]
    # COMP ~ ENG + MAR + TEACH
    b4, p4 = ols_full(COMP, X_of(ENG, MAR, TEACH))
    d_eng, d_mar, d_teach = b4[1], b4[2], b4[3]
    pd_eng, pd_mar, pd_teach = p4[1], p4[2], p4[3]
    return [(a_mar, pa_mar), (a_teach, pa_teach), (b, pb), (c, pc),
            (d_eng, pd_eng), (d_mar, pd_mar), (d_teach, pd_teach)]

no = run_chain(False)
yes = run_chain(True)

rows = [
    ('MAR->VAL (H1a)', '边缘化→价值感'),
    ('TEACH->VAL (H1b)', '教师支持→价值感'),
    ('VAL->MOT (H2)', '价值感→动机'),
    ('MOT->ENG (H3)', '动机→投入'),
    ('ENG->COMP (H4)', '投入→素养'),
    ('MAR->COMP (H6)', '边缘化→素养(直接)'),
    ('TEACH->COMP (H7)', '教师支持→素养(直接)'),
]
print('='*100)
print('稳健性检验：加控制变量前后，7 条核心路径对比')
print('-'*100)
print(f'{"路径":22s} | {"无控制β":>8s} {"p":>8s} | {"加控制β":>8s} {"p":>8s} | 结论')
print('-'*100)
for (name, _), (b0, p0), (b1, p1) in zip(rows, no, yes):
    s0 = '***' if p0<.001 else ('**' if p0<.01 else ('*' if p0<.05 else 'ns'))
    s1 = '***' if p1<.001 else ('**' if p1<.01 else ('*' if p1<.05 else 'ns'))
    stable = '稳定' if (s0 != 'ns') == (s1 != 'ns') and (b0*b1 > 0) else '⚠️变化'
    print(f'{name:22s} | {b0:8.3f} {p0:8.3f}{s0:4s} | {b1:8.3f} {p1:8.3f}{s1:4s} | {stable}')
print('-'*100)
print('判定：若核心路径在加控制后仍显著、方向不变，则结论稳健。')
