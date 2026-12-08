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

待补截图：打开shici/logs/environment.txt，显示版本、目录、scrapy list；这是本轮真实记录。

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

待补截图：stages/phase1/spiders/tangshi.py第9—21行与shici/logs/phase1_terminal.txt；真实HTML节点见shici/logs/html_analysis.json。阶段运行时未截图，不能补拍后声称是当时终端画面。

## 第二阶段：列表数据与CSV（第2课时，单元4—6）

### 1. Item与输出

- Item中声明的字段：name、author、content、url，均为scrapy.Field()。
- 本阶段实际赋值的字段：name、author；未赋值content和url。
- `yield item` 所在位置：第二阶段 tangshi.py 的parse()循环末尾；阶段源码保存在stages/phase2/spiders/tangshi.py。
- 解释 `print()` 和 `yield` 的区别：print只显示文字；yield将Item交给Scrapy导出器或管道处理，不会在第一首就结束循环。

**截图：** Item定义和输出代码。

待补截图：stages/phase2/items.py第4—9行、spiders/tangshi.py第10—23行。每次循环创建一个Item，yield交给Scrapy导出。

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

待补截图：Notebook“列表CSV核对”及shici/data/tangshi_list.csv表头。真实输出已保存，10条均通过断言。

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

待补截图：最终tangshi.py第20—42行。Request携带kk中的Item，详情回调接收后输出完整Item。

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

待补截图：Notebook“详情JSON核对”“三首诗真实网页核对”，以及真实网页行宫、杂诗、哥舒歌的div.contson。HTTP核对已完成，浏览器开发者工具检查与截图未完成。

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

待补截图：settings.py数据库配置（必须遮住密码）、Notebook“数据库准备”“持久保存真实入库前计数”。本轮入库前真实计数为0，已提前写入日志。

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

待补截图：pipelines.py第17—24行与settings.py管道字典。INSERT采用参数化SQL，每条commit一次。

### 3. 本轮入库核对

- 本轮实际运行命令：`scrapy crawl tangshi -O data/tangshi_mysql.json -s FEED_EXPORT_FIELDS=name,author,content -s TELNETCONSOLE_ENABLED=False -s LOG_FILE=logs/phase4.log`
- 入库前条数：0（爬虫运行前已保存于logs/before_count.json）
- 入库后条数：10
- 本轮新增条数：10
- 本轮JSON路径和条数：shici/data/tangshi_mysql.json；10条
- 最后10条数据库记录与JSON是否逐字段一致：是；相同字段顺序组成元组，双方排序后断言通过。
- 是否出现ERROR或弃用警告，分别怎样处理：四阶段爬虫日志没有ERROR；Scrapy对管道spider参数有弃用警告，保留教师框架，实际入库成功。Notebook首次使用旧容器环境密码报1045，已保留错误输出；改用教师当前配置后认证成功。
- 若误运行多次、站点变化或未达到10条，如实说明：第四阶段只运行一次，没有重复入库。前三阶段依次运行，阶段代码已分别保存；截图尚未完成。

**截图：** 前后计数与逐字段比较结果。

待补截图：Notebook“本轮入库核对”“保存本轮核对结果”。输出0→10，新增10条，数据库与JSON逐字段一致。

## 四个代码理解题

1. 找到获取所有诗词节点和提取名称、作者的代码，解释 `response.xpath()` 与 `row.xpath()` 的区别。

答：shici/shici/pipelines.py的process_item()第19行values按name、author、content排列，第20行INSERT三列和三个%s按同一顺序对应，第21行execute传参数，第22行commit保存。表只有自增id主键，没有业务去重规则，重复运行会再插入；-O只覆盖导出文件，不操作数据库。本轮从0增至10，只运行一次入库。tangshi.py的parse_detail()第36行用string(//div[@class='contson'])取节点及其后代全部文字；第38行仅replace换行与空格。真实回访行宫、杂诗、哥舒歌，按名称定位JSON比较全文，三首br后的句子均保留，例如行宫包含“白头宫女在，闲坐说玄宗。”。tangshi.py的parse()第25—29行yield scrapy.Request，meta={"kk": item}把当前Item附在本条请求上，callback=self.parse_detail指定回调。parse_detail()第33行用response.meta["kk"]取回，第39行补正文，第42行才yield完整Item。最终shici/shici/spiders/tangshi.py的parse()第11行用response.xpath("//div[@class='typecont']//span")[:10]找全页前10个节点；第14、15行用row.xpath("a/text()")、row.xpath("text()")提取当前诗的名称和作者。response范围是整页，row范围是当前span。

2. 找到详情Request和回调函数的代码，说明Item怎样从列表页传给详情页，以及完整Item在哪里输出。

答：

3. 找到正文XPath和清洗代码，解释为什么使用 `string(...)`，怎样验证没有漏掉后半首诗。

答：

4. 找到INSERT和提交代码，说明三个字段怎样对应SQL占位符；解释为什么重复运行仍可能重复入库，以及 `-O` 是否会清空数据库。

答：

## 问题处理与AI使用

| 实际问题或报错 | 定位证据 | 修改位置与原因 | 重新验证结果 |
|---|---|---|---|
| 旧工作区环境变量密码认证1045 | Notebook保留真实错误 | 教师l05-mysql.ps1明确旧工作区密码不变；使用指导书当前凭据 | MySQL 8.4.11；新增10条，逐字段一致 |

- 是否使用AI；用于哪些位置：是。Codex辅助补全教师留空、执行命令、验证真实HTML/XPath、运行Notebook核对、排查配置差异、整理报告和上传。
- 对AI建议怎样进行网页、代码或数据核对：真实HTTP响应验证XPath；Scrapy实际导出；Notebook读取文件与数据库并执行断言；按诗名回访行宫、杂诗、哥舒歌比较完整正文。

## 提交自查

- [x] 四阶段代码已补全，工程文件已保存。
- [x] CSV、两份JSON和必要日志完整。
- [x] Notebook保留真实统计与核对输出，未用手工数据冒充结果。
- [ ] 截图与四阶段对应，解释了关键代码。
- [x] 保留已有数据库数据，没有清表凑数量。
- [x] 密码与认证信息已遮挡，未混入教师答案和无关文件。
- [ ] 上传到原GitHub作业仓库，并向学习通提交原仓库链接。

未完成项及原因：截图控制接口无法可靠操控编辑器，所有截图待补；没有生成或伪造图片。前三阶段真实代码、输出、日志均已按阶段保留，但没有当时的终端截图。浏览器开发者工具检查未完成，使用真实HTTP和XPath验证替代。学习通由本人提交。GitHub上传结果见最终汇报。
