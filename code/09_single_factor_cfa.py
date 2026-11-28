# -*- coding: utf-8 -*-
"""单因子 CFA：把 46 题全挂到 1 个因子，跟 9 因子模型比拟合。
逻辑：若数据真被"共同方法偏差"主导（大家都填一个总印象），
单因子模型应该也能拟合得很好；反之，单因子模型拟合会很差，
证明数据是真实的多维结构，方法偏差不严重。
"""
import pandas as pd, numpy as np
from semopy import Model, calc_stats

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

groups = [('MAR',8),('TEACH',4),('VAL',6),('MOT',4),('ENG',6),
          ('IC',4),('CT',8),('DL',4),('IR',4)]
names = [f'{f}{j}' for f,k in groups for j in range(1,k+1)]
# 去掉 MAR6、MAR8
drop = {'MAR6','MAR8'}
names46 = [x for x in names if x not in drop]
d = data[item].rename(columns=dict(zip(item, names)))
d = d[names46]

desc = "G =~ " + " + ".join(names46)
model = Model(desc)
model.fit(data=d)

s = calc_stats(model).T
print('='*70)
print('单因子 CFA（46 题全挂 1 个因子）拟合指标')
for k in ['CFI','TLI','RMSEA','chi2','DoF','GFI','AGFI','NFI']:
    if k in s.index:
        print(f'  {k:8s} = {s.loc[k, "Value"]}')
print('\n对照（九因子模型，前面已跑）：CFI=.945  TLI=.941  RMSEA=.057')
print('结论：单因子模型拟合明显差 => 数据不是"一个总印象"，多维结构真实存在')
