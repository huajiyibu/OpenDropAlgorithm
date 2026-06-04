import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False



x_h = [1, 2, 3, 4, 5]
serial = [9624, 18756, 27937, 37121, 46301]
parallel = [9624, 10850, 12184, 14527, 17874]

width = 0.35
x_pos = range(len(x_h))

plt.figure(figsize=(10, 6))
plt.bar([i - width/2 for i in x_pos], serial, width, label='串行执行', color='#1f77b4')
plt.bar([i + width/2 for i in x_pos], parallel, width, label='并行执行', color='#ff7f0e')

for i in x_pos:
    plt.text(i - width/2, serial[i] + 500, str(serial[i]), ha='center', fontsize=9)
    plt.text(i + width/2, parallel[i] + 500, str(parallel[i]), ha='center', fontsize=9)

plt.xlabel('液滴数量')
plt.ylabel('执行时间 (ms)')
plt.title('多液滴并发场景性能测试')
plt.xticks(x_pos, x_h)
plt.legend()
plt.grid(True, axis='y', linestyle='--', alpha=0.7)

plt.savefig('柱状图.png', dpi=100, bbox_inches='tight')
print('柱状图已保存为: 柱状图.png')