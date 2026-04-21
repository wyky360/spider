# Question Bank Spider

用于请求接口并导出题库为 `questions.json`。

## 环境要求

- Python 3.10+

## 安装依赖

```bash
pip install -r requirements.txt
```

## 运行

```bash
python main.py
```

运行成功后，会在当前目录生成 `questions.json`。

## 自动获取 token 和 payload

如果你已经在浏览器里成功请求过目标接口，可以把开发者工具导出的 HAR 文件放到项目根目录。

推荐使用 `Chrome` 或 `Edge`，步骤如下。

### 1. 打开目标页面

先正常登录站点，并进入会触发题库接口的页面。

目标接口是：

```text
https://igw.gdskills.cn/exam/question-bank-brushes/start-brush
```

### 2. 打开开发者工具

在页面里按下面任意一种方式打开开发者工具：

- `F12`
- `Ctrl + Shift + I`
- 右键页面，选择“检查”

然后切到 `Network` 面板。

### 3. 开始抓包前先做这两件事

在 `Network` 面板里：

1. 勾选 `Preserve log`
   这样页面跳转或接口刷新后，请求记录不会丢。
2. 点击左上角清空按钮
   先把旧请求清掉，避免后面导出时混入无关内容。

### 4. 重新触发目标接口

回到页面里重新执行一次会触发题库加载的操作，例如：

- 重新进入刷题页面
- 重新点击开始刷题
- 重新打开对应题库

然后回到 `Network` 面板，在请求列表里查找：

```text
question-bank-brushes/start-brush
```

你也可以直接在 `Network` 上方的过滤框里输入：

```text
start-brush
```

### 5. 确认抓到的是正确请求

点开这条请求，重点看两个地方：

1. `Headers`
   里面应该能看到 `user-token`
2. `Payload` 或 `Request Payload`
   里面应该能看到类似下面这些字段：

```json
{
  "questionBankBrushId": "...",
  "questionCount": 754,
  "type": 1,
  "limitedTime": 0,
  "orgId": "...",
  "platformCode": "gdskills",
  "userId": "..."
}
```

注意：

- 如果这里的 `questionCount` 是 `1`，那么导出的 HAR 也只会得到 1 道题
- 最好确认它是你要抓取的那一次“整库请求”

### 6. 导出 HAR

在 `Network` 请求列表空白处右键，选择：

- `Save all as HAR with content`

某些中文浏览器界面会显示成：

- `将所有内容另存为 HAR`
- `保存所有请求为 HAR`

保存后，把文件放到项目根目录，并命名为：

```text
request.har
```

### 7. 运行项目

放好 `request.har` 后，直接运行：

```bash
python main.py
```

程序会自动从 `request.har` 中提取并生成 `request_config.json`，其中包含：

- `url`
- `user-token`
- 请求头
- 请求体 `payload`

后续请求会由 `config.py` 读取 `request_config.json` 来发起。

首次运行时，如果存在 `request.har` 且不存在 `request_config.json`，程序会自动生成该文件。
如果你重新导出了新的 `request.har`，想重新生成配置，只需要删除旧的 `request_config.json` 后再运行一次。

这样你可以先打开 `request_config.json`，检查：

- `token` 是否正确
- `payload.questionCount` 是否正确
- `payload.questionBankBrushId` 是否正确

如果项目根目录没有 `request.har`，但已经存在 `request_config.json`，程序也可以直接使用该文件运行。

如果你想手动调整请求参数，也可以直接编辑 `request_config.json`。

### 常见问题

#### 1. 运行后只导出 1 道题

优先打开 `request_config.json` 检查：

```json
"questionCount": 1
```

这说明你导出的 HAR 里记录到的不是整库请求，而是单题或试探请求。
重新抓一次真正的题库加载请求即可。

#### 2. 更换了新的 HAR，但程序还是用旧配置

因为程序首次会把 HAR 解析成 `request_config.json`，后续默认直接读这个文件。

如果你重新导出了 HAR，需要先删除旧的：

```text
request_config.json
```

再重新运行：

```bash
python main.py
```

#### 3. HAR 里有 token，是否安全

`request.har` 和 `request_config.json` 都可能包含敏感信息。

请注意：

- 不要把它们上传到 GitHub
- 不要发给他人
- 项目中的 `.gitignore` 已经默认忽略了这两个文件
