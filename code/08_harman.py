# -*- coding: utf-8 -*-
"""Harman 单因子检验：查共同方法偏差（Common Method Bias）
做法：把 46 道题（删 MAR6/MAR8）的相关矩阵做特征值分解，
看"强行只抽 1 个因子"能解释多少总方差。
标准：< 50% 通过（Podsakoff et al., 2003）；< 40% 更理想。
"""
import pandas as pd, numpy as np

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

# 46 题（去掉 MAR6=index5、MAR8=index7）
items46 = [c for i, c in enumerate(item) if i not in [5, 7]]
X = data[items46].values
p = len(items46)

R = np.corrcoef(X.T)
R = (R + R.T) / 2  # 保证对称
eig = np.sort(np.linalg.eigvalsh(R))[::-1]

prop_first = eig[0] / p * 100
print('='*70)
print(f'Harman 单因子检验（{p} 道题，n={len(data)}）')
print('-'*70)
print(f'  第 1 因子特征值 = {eig[0]:.2f}')
print(f'  单因子解释总方差 = {prop_first:.2f}%')
print(f'  判定标准：< 50% 通过')
print(f'  结论：{"✅ 通过（无严重共同方法偏差）" if prop_first < 50 else "❌ 未通过（存在共同方法偏差风险）"}')
print('-'*70)
print('  前 10 个因子特征值（对比用，看是否第一个因子一家独大）:')
for i, v in enumerate(eig[:10], 1):
    print(f'    因子{i}: {v:.2f}  ({v/p*100:.2f}%)')
