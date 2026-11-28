# -*- coding: utf-8 -*-
"""问卷数据清洗 + 信度分析（按题目）"""
import pandas as pd, numpy as np, re

files = {
    'A': r'C:/Users/Administrator/Downloads/400429336_按序号_中学生信息科技学习情况调查问卷（2）_752_752.xlsx',
    'B': r'C:/Users/Administrator/Downloads/400429745_按序号_中学生信息科技学习情况调查问卷（3）_475_475.xlsx',
    'C': r'C:/Users/Administrator/Downloads/400429677_按序号_中学生信息科技学习情况调查问卷（4）_151_151.xlsx',
}

dfs = []
for s, f in files.items():
    d = pd.read_excel(f)
    d['学校'] = s
    dfs.append(d)
data = pd.concat(dfs, ignore_index=True)

# 48 道计分题（列 9:57）
item = list(data.columns[9:57])
assert len(item) == 48, f'题项数异常: {len(item)}'
data[item] = data[item].apply(pd.to_numeric, errors='coerce')

# 用时解析
def ps(x):
    m = re.match(r'(\d+)', str(x).strip())
    return int(m.group(1)) if m else None
data['用时秒'] = data['所用时间'].apply(ps)

# 题面（用于题目级解读）
题面 = {
 'MAR1': '被换成其他课', 'MAR2': '节数比课表少', 'MAR3': '考试被取消', 'MAR4': '学校不重视',
 'MAR5': '被当副科', 'MAR6': '老师不认真教', 'MAR7': '学到东西少', 'MAR8': '想打游戏',
 'TEACH1': '老师认真备课', 'TEACH2': '讲得清楚', 'TEACH3': '能学到有用', 'TEACH4': '课堂有条理',
 'VAL1': '对以后有用', 'VAL2': '升学就业有帮助', 'VAL3': '感兴趣', 'VAL4': '快乐',
 'VAL5': '做好任务很棒', 'VAL6': '和语数一样重要',
 'MOT1': '本身有意思', 'MOT2': '琢磨难题', 'MOT3': '时间过得快', 'MOT4': '自己想学好',
 'ENG1': '充满干劲', 'ENG2': '精力充沛', 'ENG3': '自豪', 'ENG4': '充满热情',
 'ENG5': '专心忘时间', 'ENG6': '注意力集中',
 '意识1': '判断真假', '意识2': '知道去哪找', '意识3': '判断来源', '意识4': '表达想法',
 '思维1': '步骤设计清楚', '思维2': '拆小问题', '思维3': '多种办法', '思维4': '讨论难题',
 '思维5': '先想对错', '思维6': '不轻信', '思维7': '想清再动手', '思维8': '换方法再试',
 '数字1': '用设备学习', '数字2': '软件做作品', '数字3': '数字工具管理', '数字4': '尝试新工具',
 '责任1': '不转未核实消息', '责任2': '保护账号密码', '责任3': '文明发言', '责任4': '言行负责',
}

# ---------- 剔除无效问卷 ----------
all_same = data[item].nunique(axis=1) == 1   # 全卷48题同分
too_fast = data['用时秒'] < 60                # 用时<60秒
drop = all_same | too_fast
clean = data[~drop].copy()
print('=' * 60)
print(f'清洗：原始 {len(data)}  →  剔除 {drop.sum()}  →  剩余 {len(clean)}')
print(f'  其中 全卷同分 {all_same.sum()}，用时<60秒 {too_fast.sum()}，重叠 {(all_same & too_fast).sum()}')

# ---------- 反向题确认 ----------
print('\n反向题：本问卷 48 题均为正向表述，无反向题，无需反向计分。')

# ---------- Cronbach α ----------
def alpha(df):
    k = df.shape[1]
    if k < 2:
        return np.nan
    vs = df.var(ddof=1).sum()
    vt = df.sum(axis=1).var(ddof=1)
    if vt == 0:
        return np.nan
    return (k / (k - 1)) * (1 - vs / vt)

groups = [
    ('MAR 边缘化', 0, 8), ('TEACH 教师认真', 8, 12), ('VAL 价值感', 12, 18),
    ('MOT 动机', 18, 22), ('ENG 投入', 22, 28),
    ('信息意识', 28, 32), ('计算思维', 32, 40), ('数字化创新', 40, 44), ('信息责任', 44, 48),
    ('素养(二阶20题)', 28, 48),
]
print('\n' + '=' * 60)
print('Cronbach α 信度（清洗后 n=%d）' % len(clean))
for name, a, b in groups:
    av = alpha(clean[item[a:b]])
    j = '良好' if av >= .8 else ('可接受' if av >= .7 else ('偏低' if av >= .6 else '差'))
    print(f'  {name:14s} 题数{b-a:2d}  α={av:.3f}  [{j}]')

# ---------- 题目质量：item-total 相关 + 删题后α（仅输出有问题的题） ----------
print('\n' + '=' * 60)
print('题目质量诊断（r_it < 0.30 或 删题后α明显升高的题）')
短名 = {0:'MAR',8:'TEACH',12:'VAL',18:'MOT',22:'ENG',28:'意识',32:'思维',40:'数字',44:'责任'}
for name, a, b in groups[:-1]:  # 不分析二阶整体
    sub = clean[item[a:b]]
    k = sub.shape[1]
    total = sub.sum(axis=1)
    base_alpha = alpha(sub)
    for j in range(k):
        rest = total - sub.iloc[:, j]
        r_it = sub.iloc[:, j].corr(rest)
        sub2 = sub.drop(sub.columns[j], axis=1)
        a_del = alpha(sub2)
        if r_it < 0.30 or a_del - base_alpha > 0.03:
            key = f'{短名[a]}{j+1}'
            print(f'  [注意] {name} 第{j+1}题({题面.get(key,"")}): r_it={r_it:.2f}, 删后α {base_alpha:.3f}→{a_del:.3f}')

# ---------- 天花板/地板效应（按题） ----------
print('\n' + '=' * 60)
print('天花板/地板效应（均值>4.5 或 <1.5）')
for name, a, b in groups[:-1]:
    for j in range(a, b):
        m = clean[item[j]].mean()
        sd = clean[item[j]].std()
        if m > 4.5 or m < 1.5:
            print(f'  {name} 第{j-a+1}题({题面.get(f"{短名[a]}{j-a+1}","")}): 均值={m:.2f} SD={sd:.2f}')

# ---------- 保存干净数据 ----------
out = r'C:/Users/Administrator/WorkBuddy/2026-11-22-08-30-16/问卷数据_清洗后.xlsx'
clean.to_excel(out, index=False)
print('\n已保存干净数据 →', out, f'（{len(clean)} 份 × {len(clean.columns)} 列）')
