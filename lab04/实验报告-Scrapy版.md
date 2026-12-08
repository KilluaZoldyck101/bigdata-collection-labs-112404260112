# 实验四报告：古诗词采集（Scrapy版）

- 班级：
- 姓名：
- 学号：
- 实验总学时：4课时（每阶段1课时）
- 第1课时实验日期：2026-12-08
- 第2课时实验日期：2026-12-08
- 第3课时实验日期：2026-12-08
- 第4课时实验日期：2026-12-08
- Python、Scrapy、MySQL实际版本：Python 3.12.3；Scrapy 2.19.0；MySQL 8.4.11
- GitHub原作业仓库链接：https://github.com/KilluaZoldyck101/bigdata-collection-labs-112404260112

对应教师提供的《实验指导书-Scrapy版.md》（原资料保留在D盘，未将教师完整资料上传）。四阶段填写这一份报告，最后统一提交。截图放入 `images/`，显示文件名或Notebook单元位置，框出关键代码并用2—3句话解释。只填写真实结果；未完成时填写实际报错和原因。连接密码及认证信息打码。

## 第一阶段：建立工程、分析列表（第1课时，单元1—3）

### 1. 环境与工程

- 启动方式：复用已经运行的原课程Docker工作区和MySQL容器，没有重建或升级。通过docker exec运行Scrapy。
- Terminal中实际工作目录：/home/pwuser/workspace/lab04/shici
- `scrapy.cfg` 的位置：/home/pwuser/workspace/lab04/shici/scrapy.cfg
- 工程名与爬虫名：shici / tangshi
- `scrapy list` 的结果：tangshi（真实输出见 shici/logs/environment.txt）

**截图：** 版本、工程目录和爬虫名称。

![phase1_environment](images/phase1_environment.png)

图中为JupyterLab打开的environment.txt，保留此前实际运行的版本、工程目录及scrapy list结果。此次仅展示原记录，没有重新部署或重跑爬虫。

### 2. 网页分析与列表解析

| 目标 | HTML位置或属性 | 实际使用的XPath | 为什么这样写 |
|---|---|---|---|
| 一首诗的节点 | div.typecont内的span | `//div[@class='typecont']//span` | 定位每首诗，切片前10条 |
| 名称 | span/a文字 | `a/text()` | 当前诗的标题 |
| 作者 | span直接文本 | `text()` | 括号作者在a外 |
| 详情链接 | a的href属性 | `a/@href` | 当前诗详情相对地址 |

- 列表页实际地址、状态或跳转：http://www.bspider.top/gushiwen/ts → /ts/，301后200；真实HTTP回访为200。
- 本轮找到的节点数：10（已使用[:10]限制）
- 为什么作者不能用 `a/text()` 提取：a内是诗名，作者括号文本在span直接文本节点，应使用text()。
- 为什么字段提取用 `row.xpath()` 而不是从整张页面重新取第一条：row只代表当前诗，循环时分别取当前诗的字段，避免反复得到第一首。

**截图：** 一个真实HTML节点、关键XPath和10组名称作者输出。

![phase1_saved_html_node](images/phase1_saved_html_node.png)

![phase1_xpath](images/phase1_xpath.png)

![phase1_names_authors](images/phase1_names_authors.png)

图中分别为此前HTTP请求保存的真实HTML节点、第一阶段存档源码和十组诗名作者输出。作者括号位于span的直接文本中；此次补拍存档界面，不是重新运行时的终端画面。现场列表页和Elements截图已补齐，见下图。

![真实列表页及HTML节点](images/phase1_live_list_html.png)

本图直接截取当前Chrome中的真实教材列表页及Elements面板。红框展示div.typecont内的span、a的href以及a外的作者文本，与第一阶段使用的XPath对应；没有重新运行爬虫。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：name、author、content、url，均为scrapy.Field()。
- 本阶段实际赋值的字段：name、author；未赋值content和url。
- `yield item` 所在位置：第二阶段 tangshi.py 的parse()循环末尾；阶段源码保存在stages/phase2/spiders/tangshi.py。
- 解释 `print()` 和 `yield` 的区别：print只显示文字；yield将Item交给Scrapy导出器或管道处理，不会在第一首就结束循环。

**截图：** Item定义和输出代码。

![phase2_items](images/phase2_items.png)

![phase2_yield](images/phase2_yield.png)

图中为实际Item定义和第二阶段存档源码。四个字段均声明为Field，但第二阶段只给name、author赋值，并在循环中yield item。

### 2. CSV保存与回读

- 实际运行命令：`scrapy crawl tangshi -O data/tangshi_list.csv -s FEED_EXPORT_FIELDS=name,author -s FEED_EXPORT_ENCODING=utf-8-sig -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase2.log`
- CSV路径：shici/data/tangshi_list.csv
- 编码与表头顺序：CSV为utf-8-sig，表头name,author；全局仍为utf-8。
- CSV回读记录数（不含表头）：10
- 缺失数量与不同名称数量：name缺失0，author缺失0；不同名称10。
- `phase2.log` 的 `item_scraped_count`：10

| 样本 | 诗名 | 作者 | 与网页是否一致 | 差异与处理 |
|---|---|---|---|---|
| 第一条 | 行宫 | 元稹 | 与真实列表HTML一致 | 无差异 |
| 中间一条 | 杂诗 | 王维 | 与真实列表HTML一致 | 无差异 |
| 最后一条 | 哥舒歌 | 西鄙人 | 与真实列表HTML一致 | 无差异 |

**截图：** 实际表头、pandas回读结果及统计。

![phase2_csv_file](images/phase2_csv_file.png)

![phase2_csv_notebook](images/phase2_csv_notebook.png)

![phase2_csv_statistics](images/phase2_csv_statistics.png)

图中为Scrapy实际导出的CSV及Notebook原有回读输出。表头顺序是name、author，原核对结果为10条且两列无缺失；此次没有重新执行单元。

## 第三阶段：详情请求与正文（第3课时，单元7—9）

### 1. 请求与数据传递

- 一条真实相对链接：/gushiwen/ts/shiwenv_45c396367f59
- 补全后的实际请求地址：http://www.bspider.top/gushiwen/ts/shiwenv_45c396367f59
- Request中meta的键名和保存的对象：kk；当前循环新建的ShiciItem对象。
- callback指定的方法：self.parse_detail
- 接收Item的位置：tangshi.py第33行，parse_detail()内response.meta["kk"]。
- 为什么callback后面不加括号：传入方法本身，让Scrapy收到响应后调用；加括号会立即执行。
- 为什么不能用一个全局变量保存“当前诗名”：异步请求完成顺序可能不同，全局变量会被下一首覆盖，造成名称与正文错配。
- 本阶段在哪里输出完整Item，列表回调中原有的 `yield item` 怎样处理：只在parse_detail()第42行yield item；列表parse()改为yield Request，没有保留yield item。

**截图：** 发出Request、传递meta、接收meta及输出Item的代码。

![phase3_request_meta](images/phase3_request_meta.png)

![phase3_parse_detail](images/phase3_parse_detail.png)

图中为已验证成功的最终爬虫文件，没有修改代码。Request通过meta的kk携带当前Item，parse_detail接收后用string提取正文，最后yield完整Item。

### 2. 正文与JSON核对

- 正文XPath：`string(//div[@class='contson'])`
- 使用 `string(...)` 的原因：读取容器与后代节点全部文本，保留br前后的诗句。
- 正文清洗去掉哪些字符，保留哪些内容：仅按教师代码replace去掉\n和普通空格，保留标点和异文注释，例如山中送别的“(明年一作：年年)”。
- JSON路径：shici/data/tangshi_detail.json
- 实际记录数、缺失数、不同名称数量：10条；name、author、content缺失均0，正文无空字符串；不同名称10。

| 诗名 | 作者是否正确 | 正文是否完整 | `<br>`前后诗句是否都保留 | 差异与处理 |
|---|---|---|---|---|
| 行宫 | 正确 | 完整 | 是，br后句与JSON一致 | 无差异；真实HTML见web_comparison.json |
| 杂诗 | 正确 | 完整 | 是，br后句与JSON一致 | 无差异；真实HTML见web_comparison.json |
| 哥舒歌 | 正确 | 完整 | 是，br后句与JSON一致 | 无差异；真实HTML见web_comparison.json |

**截图：** 正文HTML、解析代码、统计和3首诗的网页与结果对照。

![phase3_json_statistics](images/phase3_json_statistics.png)

![phase3_three_poems_comparison](images/phase3_three_poems_comparison.png)

图中为Notebook保存的JSON统计及三首诗真实HTTP回访对照输出，均来自此前运行。原输出显示10条、三字段缺失均为0，行宫、杂诗、哥舒歌的br后句和JSON全文一致；现场详情页和Elements截图已补齐，见下列三图。

![行宫真实详情页及正文HTML](images/phase3_live_xinggong.png)

本图为当前Chrome中的“行宫”详情页，下方展开div.contson和br。正文前后两句与此前JSON中的“寥落古行宫，宫花寂寞红。白头宫女在，闲坐说玄宗。”一致。

![杂诗真实详情页及正文HTML](images/phase3_live_zashi.png)

网站详情标题显示“杂诗三首·其二”，列表名称为“杂诗”，两者对应同一详情链接。下方contson中的两段诗句和br均清晰展示，正文与此前采集结果一致。

![哥舒歌真实详情页及正文HTML](images/phase3_live_geshuge_hd_user.png)

本图由本人在真实Chrome页面手动截图，Codex只在原始PNG上添加红框，像素尺寸保持不变。红框对应网页正文以及Elements中的contson、br和前后两句，均与此前JSON一致，没有重新采集或执行Notebook。

## 第四阶段：MySQL入库与验证（第4课时，单元10—13）

### 1. 连接与建表

| 参数 | 实际值（密码打码） | 含义 |
|---|---|---|
| host | mysql | 数据库服务名 |
| port | 3306 | 容器网络端口 |
| user | student | 教学账号 |
| password | ****** | 当前教师配置；本地保留，上传版通过环境变量恢复 |
| database | smartpark_lab | 课程数据库 |

- 为什么host使用服务名而不是localhost：MySQL在另一个容器中；localhost指工作区容器自己，mysql是课程Docker网络服务名。
- 建表执行结果；已有表是否保留：执行CREATE TABLE IF NOT EXISTS成功。查询时无同名表，创建后入库前计数0；没有清表。
- 表中id的作用：自增主键，不由Item赋值；用于查询最后插入的10条。

**截图：** 配置（密码打码）、建表及本轮入库前条数。

![phase4_settings](images/phase4_settings.png)

![phase4_create_table_sql](images/phase4_create_table_sql.png)

![phase4_saved_before_count](images/phase4_saved_before_count.png)

图中为原作业仓库已有的脱敏settings.py配置与Notebook原建表、入库前计数输出；配置以环境变量读取密码，不显示真实凭据。原计数0是在此前爬虫运行前取得并保存的；本次没有重跑数据库准备单元或执行建表SQL。

### 2. 管道与字段对应

- 连接在哪个方法建立：pipelines.py的open_spider()第5—15行。
- 单条数据在哪个方法处理：process_item()第17—24行。
- 管道类怎样在settings.py中启用：ITEM_PIPELINES = {"shici.pipelines.MySQLPipeline": 300}；仅一份有效定义。
- `commit()` 和 `return item` 分别有什么作用：commit提交本条INSERT；return item交回Scrapy供JSON导出。

| SQL列名（按顺序） | 对应Item键 | 对应values中第几个值 |
|---|---|---|
| name | item["name"] | 1 |
| author | item["author"] | 2 |
| content | item["content"] | 3 |

**截图：** 管道代码、参数化SQL及启用配置。

![phase4_pipeline](images/phase4_pipeline.png)

![phase4_settings](images/phase4_settings.png)

图中为MySQLPipeline的实际连接和参数化INSERT、commit代码，以及启用管道的配置。红框用于定位关键代码，截图没有重绘界面；本次没有调用管道或执行入库。

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log`
- 入库前条数：0（爬虫运行前已保存于logs/before_count.json）
- 入库后条数：10
- 本轮新增条数：10
- 本轮JSON路径和条数：shici/data/tangshi_mysql.json；10条
- 最后10条数据库记录与JSON是否逐字段一致：是；相同字段顺序组成元组，双方排序后断言通过。
- 是否出现ERROR或弃用警告，分别怎样处理：四阶段爬虫日志没有ERROR；Scrapy对管道spider参数有弃用警告，保留教师框架，实际入库成功。Notebook首次使用旧容器环境密码报1045，已保留错误输出；改用教师当前配置后认证成功。
- 若误运行多次、站点变化或未达到10条，如实说明：第四阶段只运行一次，没有重复入库。前三阶段依次运行，阶段代码已分别保存；本次已补拍源码、数据及历史输出，本次另已补齐4张现场网页与Elements截图。

**截图：** 前后计数与逐字段比较结果。

![phase4_saved_consistency_result](images/phase4_saved_consistency_result.png)

图中为Notebook此前保存的0→10、本轮新增10条及数据库与JSON逐字段一致输出。此次只打开并截图，没有重新执行核对单元、数据库准备或第四阶段爬虫。

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：最终shici/shici/spiders/tangshi.py的parse()第11行用response.xpath("//div[@class='typecont']//span")[:10]找全页前10个节点；第14、15行用row.xpath("a/text()")、row.xpath("text()")提取当前诗的名称和作者。response范围是整页，row范围是当前span。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：tangshi.py的parse()第25—29行yield scrapy.Request，meta={"kk": item}把当前Item附在本条请求上，callback=self.parse_detail指定回调。parse_detail()第33行用response.meta["kk"]取回，第39行补正文，第42行才yield完整Item。

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：tangshi.py的parse_detail()第36行用string(//div[@class='contson'])取节点及其后代全部文字；第38行仅replace换行与空格。真实回访行宫、杂诗、哥舒歌，按名称定位JSON比较全文，三首br后的句子均保留，例如行宫包含“白头宫女在，闲坐说玄宗。”。

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：shici/shici/pipelines.py的process_item()第19行values按name、author、content排列，第20行INSERT三列和三个%s按同一顺序对应，第21行execute传参数，第22行commit保存。表只有自增id主键，没有业务去重规则，重复运行会再插入；-O只覆盖导出文件，不操作数据库。本轮从0增至10，只运行一次入库。

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 浏览器调试接口超时或Debugger unattached | 之前已记录连接失败；网站本身正常 | 改用受支持的原生桌面截图和鼠标键盘操作，不连接Debugger | 4张现场截图已取得，未重新运行实验 |
| 截图清晰度不足 | 逐张检查原像素文字，旧图存在小视口或JPEG预览损失 | 21张改用Windows原生窗口截图，宽2560像素；哥舒歌由本人提供原始PNG，Codex只加红框，均无缩放、无有损压缩 | 22张均已替换并检查原像素文字，文件名及引用不变 |
| 旧工作区环境变量密码认证1045 | Notebook保留真实错误 | 教师l05-mysql.ps1明确旧工作区密码不变；使用指导书当前凭据 | MySQL 8.4.11；新增10条，逐字段一致 |

- 是否使用AI；用于哪些位置：是。Codex辅助补全教师留空、执行命令、验证真实HTML/XPath、运行Notebook核对、排查配置差异、整理报告和上传；本次另外用于真实界面截图、密码遮挡、红框标注和图片引用校验；高清替换时，21张截图来自受支持的原生窗口截图，最后一张哥舒歌由本人手动截图提供，Codex仅标注、替换和核对。
- 对AI建议怎样进行网页、代码或数据核对：真实HTTP响应验证XPath；Scrapy实际导出；Notebook读取文件与数据库并执行断言；按诗名回访行宫、杂诗、哥舒歌比较完整正文。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存。
- [x] CSV、两份JSON和必要日志完整。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果。
- [x] 截图与四阶段对应，解释了关键代码。
- [x] 保留已有数据库数据，没有清表凑数量。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件。
- [ ] 上传到原GitHub作业仓库，并向学习通提交原仓库链接。

未完成项及原因：22张截图已完成高清替换、红框标注及原像素清晰度检查，原始PNG及替换前备份保留，报告结构不变；哥舒歌改用独立高清图片文件名引用，以避免旧图片继续显示；实验源代码、数据和Notebook输出未修改。班级、姓名、学号仍需本人填写；学习通由本人提交。
