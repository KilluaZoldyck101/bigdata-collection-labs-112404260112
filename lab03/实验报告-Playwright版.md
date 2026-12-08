# 实验三报告：QQ邮箱采集（Playwright版）

- 班级：数据1241
- 姓名：臧曳晨
- 学号：112404260112
- 所用工具：Playwright 异步 API
- 工具版本与运行环境：Windows 11 家庭中文版；原课程 Docker 容器；容器内 Python 3.12.3、JupyterLab 4.6.3、Playwright 1.62.0、pandas 3.0.5；教师可视化增量包
- 实验Notebook文件名：`qqmail_lab03_playwright.ipynb`
- GitHub原作业仓库链接：https://github.com/KilluaZoldyck101/bigdata-collection-labs-112404260112
- 数据来源（教师练习邮件 / 自备无敏感练习邮件 / 其他，说明）：其他——经授权的 QQ 邮箱普通邮件。实验采集邮件列表和详情信息，公开数据已脱敏。

本实验依照[Playwright版实验指导书](实验指导书-Playwright版.md)完成四个阶段，代码集中在同一份 Notebook 中：单元1—2完成登录，单元3—6完成基础采集，单元7—9完成滚动与去重，单元10—12完成正文采集。

## 第一阶段：扫码登录（第1—2课时）

### 1. 环境和运行方式

- 使用的启动脚本：课程根目录的 `start-course.bat` 和教师可视化增量包中的 `start-course-visual.bat`。
- 运行位置：Docker 内 JupyterLab 的 Notebook 代码单元。JupyterLab 通过本机 `http://127.0.0.1:8888/lab` 访问，浏览器画面由本机可视化服务显示。
- 自己新建的Notebook文件名：`qqmail_lab03_playwright.ipynb`，位于原课程 `workspace/lab03/`。
- 所选工具版本：Playwright 1.62.0，使用 `async_playwright()`、`await` 和 `headless=False`。
- 启动或依赖问题及处理：Playwright 浏览器运行于 Docker 显示服务中，未在 Windows 桌面生成独立窗口。检查课程容器和可视化服务后，通过 Windows 浏览器访问显示入口，二维码正常显示。启动检查时两个课程容器均处于 `healthy` 状态。

**截图：** 下图依次展示 Docker 容器状态、JupyterLab、单元1的浏览器启动代码和可视化 Chromium 练习页。红框标出了关键代码与容器状态，Docker 截图中的个人信息已遮盖。

![Docker容器状态](images/00_docker_desktop.png)

![JupyterLab启动器](images/01_jupyter_environment.png)

![单元1启动代码](images/02_playwright_visual_start.png)

![可视化浏览器练习页](images/02_visual_browser_practice.png)

### 2. 扫码与登录判断

- 人工完成的操作：使用手机 QQ 扫描可视化窗口中的二维码并确认登录。
- 登录成功控件的定位方式和选择器：`page.locator(".frame-sidebar-menu.sidebar-menu-active")`，定位收件箱激活的侧边栏菜单。
- 等待条件与最长等待时间：`await inbox.wait_for(state="visible", timeout=600000)`，最长10分钟。
- 本次实际结果：进入收件箱，单元2输出“登录成功”。

**截图：** 单元2展示了收件箱控件定位、最长10分钟的等待条件及“登录成功”输出，关键代码已用红框标注。

![单元2登录代码与成功输出](images/03_login_success.png)

说明：程序如何区分“页面已打开”和“已经登录”？

答：打开 `mail.qq.com` 只说明登录页已加载。程序继续等待收件箱侧边栏成为可见元素；只有该控件出现才输出“登录成功”，等待超时则报错。

## 第二阶段：采集10封邮件并保存CSV（第3—4课时）

### 1. 页面分析与字段提取

| 目标 | 实际使用的定位方式 | 取值方法 |
|---|---|---|
| 一封普通邮件 | `.mail-list-page-item[data-mailid]`，并跳过含 `.gg-unread-count` 的行 | 先取 `data-mailid`，再按ID重新定位当前行 |
| 发件人 | 当前行内 `.cmp-account-nick` | `inner_text()` |
| 发件人邮箱 | 悬停当前行发件人后出现的 `.xmail-cmp-account-card .cmp-email-address` | 等待卡片可见后 `inner_text()` |
| 主题 | 当前行内 `.mail-subject` | `inner_text()` |
| 列表时间 | 当前行内 `.mail-time` | `inner_text()` |

- 如何识别并跳过聚合入口：`read_list_mail()` 检查当前行是否包含 `.gg-unread-count`；有则返回 `None`，不计入普通邮件。
- 如何确保邮箱属于当前邮件，而不是上一封的卡片：先将鼠标移到当前行时间，等待旧邮箱卡片消失；再将当前发件人滚入可视区域，等待滚动结束后悬停该发件人，并等待新卡片可见才读取地址。

**截图：** 单元3—4展示了经页面核实的字段选择器和列表解析函数。解析时先定位当前邮件行，再读取字段；单封邮件的逐字段页面对照截图未留存。

![单元3—4字段选择器和解析函数](images/04_selectors_and_parser.png)

说明：选择一个字段，解释从页面节点到自己代码中选择器的过程。

答：以邮件ID为例，在 Chromium 开发者工具中检查普通邮件行，看到行节点带 `data-mailid` 属性，因此使用 `.mail-list-page-item[data-mailid]` 获取列表并读取该属性。后续按ID重新定位，减少滚动后旧元素失效的影响。

### 2. CSV保存与回读

- 原始CSV本地路径：`private_data/mail_basic.csv`
- 公开CSV路径：`data/mail_basic_public.csv`
- 实际表头：`发件人、邮箱、主题、时间`
- 成功采集的普通邮件数：10
- CSV回读数据行数（不含表头）：10
- 是否为10条、每条4字段；若不符，说明原因：是。使用 `pd.DataFrame(records, columns=BASIC_COLUMNS)` 限定4列，以 `index=False, encoding="utf-8-sig"` 保存，再用 `pd.read_csv(..., dtype=str, keep_default_na=False)` 回读；原始表和公开表均为10行4列。

**截图：** 单元5输出采集数量10，单元6展示 `DataFrame` 构建、`to_csv()` 保存和 `read_csv()` 回读。红框标出了保存参数及条数核对代码。

![10封邮件采集输出](images/05_ten_mail_collection.png)

![单元6保存和回读](images/06_pandas_save_readback.png)

### 3. 样本核对

选取第1、6、10条记录作为样本。公开代号与本地原始CSV按行对应；现有证据只能确认字段非空，未留存网页逐字段对照截图。

| 样本 | 邮件位置或脱敏代号 | 发件人、邮箱、主题、时间是否一致 | 差异与处理 |
|---|---|---|---|
| 1 | 第1条；滚动表代号 `MAIL-0001` | CSV四字段非空；缺少网页逐字段对照证据 | 未确认逐字段一致性 |
| 2 | 第6条；滚动表代号 `MAIL-0006` | CSV四字段非空；缺少网页逐字段对照证据 | 未确认逐字段一致性 |
| 3 | 第10条；滚动表代号 `MAIL-0010` | CSV四字段非空；缺少网页逐字段对照证据 | 未确认逐字段一致性 |

**截图：** 下图记录了10条邮件的采集和CSV回读结果。第1、6、10条的网页逐字段对照截图未留存，因此本节不据此判断页面与CSV逐字段一致。

![采集条数](images/05_ten_mail_collection.png)

![CSV回读](images/06_pandas_save_readback.png)

### 第二阶段检查记录

- [x] 扫码登录和登录状态判断完成。
- [ ] 10封普通邮件采集、CSV保存和核对完成：采集与保存已完成，3条网页逐字段对照证据未留存。
- [x] 源码、原始数据、截图和本报告已在本地保存。

未完成项：第1、6、10条记录的网页逐字段对照截图未留存；现有证据仅支持CSV回读与字段非空检查。

## 第三阶段：滚动采集与邮件ID去重（第5—6课时）

### 1. 滚动与等待

- 滚动容器选择器：`.mail-list-page .ui-float-scroll-body`。
- 每批开始位置如何记录：`top = await get_box().evaluate("box => box.scrollTop")`。
- 下一屏位置如何计算：读取 `clientHeight`、`scrollHeight`，用 `min(top + height, full_height - height)` 计算下一位置。
- 怎样判断新一批已更新：滚动前保存当前 `data-mailid` 列表，滚动后 `page.wait_for_function()` 等待可见邮件ID数组变化。
- 实际停止原因（完成3批 / 末尾 / 异常，说明）：完成预设3批，无末尾或异常中止。

**截图：** 单元7根据滚动容器高度计算下一位置，等待列表ID变化后继续采集。单元8日志记录了三批新增数和累计数，关键代码已用红框标注。

![单元7滚动函数](images/07_scroll_code.png)

![滚动等待补充代码](images/07b_scroll_wait_code.png)

![单元8真实三批日志](images/08_three_batch_logs.png)

### 2. 邮件ID与去重

- 邮件ID来自哪个属性：普通邮件行的 `data-mailid`。
- `seen_ids` 在哪里创建，怎样跨批次共用：`collect_batches()` 开始时创建一个 `set()`，三批均传入同一集合；每次重新运行函数会创建新集合。
- ID何时加入集合：`parse_batch()` 读取并接受普通邮件记录后调用 `seen_ids.add(mail_id)`；已在集合中的ID直接跳过。

**截图：** 单元7展示ID读取和 `seen_ids` 集合判断；单元9对5个已处理ID进行重复采集，新增记录数为0。

![单元7读取ID及去重代码](images/07_scroll_code.png)

![单元9重复采集验证](images/09_id_deduplication.png)

| 批次 | 本批新增唯一邮件数 | 累计唯一邮件数 |
|---|---:|---:|
| 1 | 25 | 25 |
| 2 | 18 | 43 |
| 3 | 19 | 62 |

- 原始CSV：`private_data/mail_pages.csv`
- 公开CSV：`data/mail_pages_public.csv`
- CSV列数及表头：5列，`邮件ID、发件人、邮箱、主题、时间`
- CSV数据行数：62
- 唯一ID数量：62
- 重复ID数量：0
- 在同一运行中重复采集已有批次，新增条数：回放已处理的5个ID，新增0条
- 重复采集后，CSV是否增加记录：否；再次保存后的文件字节与回放前相同

**截图：** 三批采集日志与CSV回读均显示62条唯一记录；重复采集已处理ID后新增0条，CSV文件字节未变。公开CSV保留记录数量与邮件ID对应关系。

![三批日志和CSV回读](images/08_three_batch_logs.png)

![新增0条及文件未变](images/09_id_deduplication.png)

说明：为什么这项验证能证明去重，而仅仅关闭程序后重新覆盖CSV不能证明？

答：回放时沿用本次采集生成的同一个 `seen_ids` 集合，程序确实再次遇到已处理ID且返回0条；CSV字节也没有增加。重启后覆盖文件只表明写盘结果相同，无法证明运行中的重复行曾被集合拦截。

## 第四阶段：邮件详情与正文采集（第7—8课时）

### 1. 进入详情并返回

- 试采CSV本地路径：`private_data/mail_details_trial.csv`
- 先行测试的3封邮件代号：`MAIL-0001`、`MAIL-0002`、`MAIL-0003`
- 点击详情的定位方式：按 `data-mailid` 重新取得当前行，点击该行 `.mail-subject`。
- 正文容器选择器：`.mail-detail-content .qmbox`；等待可见后调用 `inner_text().strip()`。
- 返回列表和恢复位置的方法：进入前保存列表 `scrollTop`；在 `finally` 中点击 `.mail-list-page-toolbar .left-wrap > .xmail-ui-btn`，等待列表出现，写回原 `scrollTop`。
- 怎样重新定位滚动后的元素：不长期保存旧行句柄；每次调用 `get_row(mail_id)` 根据ID重新查询，并等待当前行重新附着。

**截图：** 单元10的 `read_detail()` 函数完成详情访问、正文读取、返回列表及滚动位置恢复。试采3封邮件的正文均非空，随后同一函数用于正式采集。

![单元10详情正文函数](images/10_detail_body_code.png)

### 2. 接入批次循环并核对

- 计划采集批次：3批；实际完成3批。
- 正文CSV列数及表头：7列，`邮件ID、发件人、邮箱、主题、时间、正文、附件文件`
- 实际保存正文记录数：62
- 有可见文字的正文数：62
- 空正文或失败数及原因：0；本次采集的62条 `正文` 字段均非空
- 与阶段3邮件ID范围不同的原因：一致；两个CSV的62个邮件ID集合相同，均无重复
- 原始CSV：`private_data/mail_details.csv`
- 公开CSV：`data/mail_details_public.csv`

| 样本 | 邮件代号 | 正文实际字符数 | 与详情可见文字是否一致 | 返回后能否继续 |
|---|---|---:|---|---|
| 1 | `MAIL-0001` | 665 | 程序读取可见 `.qmbox` 文本；未留逐字截图 | 是，继续采集 |
| 2 | `MAIL-0002` | 969 | 同上 | 是，继续采集 |
| 3 | `MAIL-0003` | 1421 | 同上 | 是，继续采集至62条 |

**截图：** 单元10展示正文提取函数，单元12展示正式CSV回读结果：62条记录、重复ID为0。试采字符数由本地原始CSV计算；因缺少详情页逐字对照截图，本节不据此确认正文逐字一致。

![正文函数](images/10_detail_body_code.png)

![单元12正文CSV最终验证](images/11_body_csv_validation.png)

说明：怎样确认保存的是正文，而不是主题、摘要或整个页面？正文含换行时怎样统计邮件记录数？

答：进入详情后只等待并读取 `.mail-detail-content .qmbox`，没有从列表主题、摘要或整个页面取文本；62条正文均非空。CSV用 pandas 解析，再用 `len(df)` 统计数据行；带换行的正文仍属于一个CSV字段，不按文本文件物理行数计数。详情页逐字核对仍需独立证据。

## 问题与解决

- 遇到的问题、定位过程、修改及实测结果：① Playwright 浏览器运行在 Docker 显示服务中，Windows 桌面未出现独立窗口。检查可视化入口后，通过 Windows 浏览器显示二维码并完成扫码。② 发件人悬停卡片可能保留上一封邮件的信息，因此读取新邮箱地址前先等待旧卡片消失，再悬停当前邮件行。③ 邮件列表使用独立滚动容器，程序读取其 `scrollTop`、`clientHeight` 和 `scrollHeight`，并等待列表ID变化。④ 访问详情后按邮件ID重新定位列表行，以恢复滚动位置并继续采集。最终完成10条基础记录、62条唯一记录及62条正文记录。
- 尚未解决的问题或未完成步骤：缺少3条基础邮件与网页逐字段对照、3条正文与详情页逐字对照的脱敏截图。附件下载为选做内容，本次未执行。

## 思考题

1. 人工扫码完成了什么？程序如何判断已经登录？为什么不能只用固定等待？

   答：人工扫码并在手机 QQ 上确认登录。Notebook 等待收件箱激活菜单可见后才输出“登录成功”。固定等待只经过一段时间，无法区分仍在扫码页、网络缓慢或已进入收件箱，也可能因二维码过期误判。

2. 为什么按邮件ID去重，而不按发件人或主题？结合自己的实测说明。

   答：同一发件人可以发多封邮件，不同邮件也可能同主题；`data-mailid` 对应具体邮件。本次三批累计62个不同ID、重复ID为0；用同一集合回放5个已处理ID时新增0条。

3. 列表摘要和详情正文有什么区别？返回列表后如何避免失效元素和漏采？

   答：列表展示概览字段，完整可见正文位于详情中的 `.qmbox`。点击前保存列表滚动位置，在 `finally` 中返回并恢复位置；随后按ID重新获取当前行，不复用进入详情前的旧元素。

4. 结合所选工具，说明一次真实问题的定位与修改。若使用AI，写明哪些建议经过自己的运行核对。

   答：Playwright 浏览器位于 Docker 显示服务内，初始未在 Windows 桌面出现独立窗口。检查可视化入口并打开显示页面后，二维码正常呈现；扫码后单元2输出“登录成功”。实验使用 AI 辅助梳理环境检查和代码实现思路，关键选择器、三批采集日志、CSV行列数、ID唯一性及正文非空数量均由实际运行或本地文件核对。缺少逐字页面对照证据的部分已在报告中注明。
