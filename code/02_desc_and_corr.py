# -*- coding: utf-8 -*-
"""描述统计 + 相关矩阵（结果章 Table 1 / Table 2 底子）"""
import pandas as pd, numpy as np

data = pd.read_excel(r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx')
item = list(data.columns[9:57])
assert len(item) == 48, len(item)
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

# 合成变量（各量表题目均值，1-5 刻度）
V = {}
V['MAR'] = data[item[0:8]].mean(axis=1)
V['TEACH'] = data[item[8:12]].mean(axis=1)
V['VAL'] = data[item[12:18]].mean(axis=1)
V['MOT'] = data[item[18:22]].mean(axis=1)
V['ENG'] = data[item[22:28]].mean(axis=1)
V['信息意识'] = data[item[28:32]].mean(axis=1)
V['计算思维'] = data[item[32:40]].mean(axis=1)
V['数字化'] = data[item[40:44]].mean(axis=1)
V['信息责任'] = data[item[44:48]].mean(axis=1)
V['素养(总)'] = data[item[28:48]].mean(axis=1)

df = pd.DataFrame(V)

# ---------- 描述统计 ----------
print('=' * 70)
print('描述统计（n=%d）' % len(df))
desc = pd.DataFrame({
    '均值': df.mean().round(3),
    'SD': df.std().round(3),
    '最小': df.min().round(2),
    '最大': df.max().round(2),
    '偏度': df.skew().round(2),
    '峰度': df.kurt().round(2),
})
print(desc.to_string())

# ---------- 相关矩阵（6 主变量） ----------
main = ['MAR', 'TEACH', 'VAL', 'MOT', 'ENG', '素养(总)']
print('\n' + '=' * 70)
print('相关矩阵（Pearson，6 主变量）')
corr = df[main].corr().round(3)
print(corr.to_string())
print('\n显著性：n=1290 时 |r|>0.055 即 p<0.05，|r|>0.072 即 p<0.01')

# ---------- 素养四维相关 ----------
print('\n' + '=' * 70)
print('素养四维相关矩阵')
print(df[['信息意识', '计算思维', '数字化', '信息责任']].corr().round(3).to_string())

# ---------- 保存 ----------
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/描述统计与相关矩阵.xlsx'
with pd.ExcelWriter(out) as w:
    desc.to_excel(w, sheet_name='描述统计')
    df[main].corr().to_excel(w, sheet_name='相关矩阵')
print('\n已保存 →', out)
