AI 产品横评项目

一、项目简介
本项目对五款国内主流大模型产品做横向评测，覆盖写作改写、知识问答、资料检索、代码与数学、长文本处理、多轮与指令遵循六类任务，共 30 条。采用 1 至 5 分制打分，用脚本计算总分与分类均分，输出图表和评测报告。

二、目录结构
ai项目
tasks.csv：任务集，30 条，含 id、category、name、prompt、checkpoints
scores.csv：评分表，第一行是大分类，第二行是测试项目，第三行起是模型，共 5 行模型乘 30 条任务
gen_scores.py：生成初评示例分数的脚本
analyze.py：计算分数并生成图表
评测报告.md：完整报告
评测集说明.md：任务集设计、评分规则与执行流程
评分规则.md：打分口径与扣分规则
发布稿.md：对外发布文章
分析结果.md：脚本输出的数值结果
analyze_summary.json：结果数据
charts：图表目录，含 overall.png、category.png、heatmap.png

三、运行方式
在系统 Python 环境运行，已安装 pandas 与 matplotlib。
python gen_scores.py 生成 scores.csv
python analyze.py 读取 scores.csv，生成 charts 目录与 分析结果.md
两个 CSV 均用带 BOM 的 UTF-8 编码保存，用 Excel 直接打开不会乱码。

四、数据说明
当前 scores.csv 中的分数是初评示例数据，用于打通评测流程与报告结构，不是逐条实测记录。正式发布前，按评测集逐条实测并替换为实测分数，替换后重新运行 analyze.py，再按新结果核对报告中的数字与结论。

五、如何实测校准
1. 打开五款产品网页端，按 tasks.csv 顺序逐条输入提示词。
2. 对照 checkpoints 打分，填入 scores.csv 对应模型行与测试项目列。
3. 需要多次取均值的任务跑三次，记录并取均值。
4. 运行 python analyze.py。
5. 按 分析结果.md 的新数值更新 评测报告.md 与 发布稿.md。
