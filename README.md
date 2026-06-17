# 雨课堂刷课脚本
本脚本为适配新版雨课堂界面的自动刷课工具，改进自 [LetMeFly666/YuketangAutoPlayer](https://github.com/LetMeFly666/YuketangAutoPlayer)。

前置步骤详细教程可参考原项目



## 使用方法

### 1. 安装依赖

```bash
pip install selenium
```

同时需要下载与你 Chrome 浏览器版本匹配的 [ChromeDriver](https://chromedriver.chromium.org/downloads)，并确保 `chromedriver.exe` 在项目目录下。

### 2. 配置

首次运行会自动生成 `config.ini`，编辑该文件填写以下内容：

```ini
[Settings]
headless = false          ; 是否无窗口运行，首次使用建议 false
debug = true              ; 调试模式，首次运行建议 true
course_url = 
cookie = 你的sessionid值
implicitly_wait = 10       ; 元素查找超时时间(秒)，一般不需要修改
```

### 3. 获取 Cookie

1. 用 Chrome 打开雨课堂并登录
2. 按 `F12` 打开开发者工具 → `Application` → `Cookies`
3. 找到 `sessionid`，复制其值填入 `config.ini`

### 4. 运行

```bash
python main.py
```

首次运行建议开启 `debug = true`，根据输出信息确认脚本能正确识别页面元素。

## 注意事项

- 本脚本仅供学习交流使用
- 请确保你的网络环境可以正常访问雨课堂
- Cookie 有效期有限，失效后需重新获取
- ChromeDriver 版本需与 Chrome 浏览器版本匹配

## 致谢
- [LetMeFly666/YuketangAutoPlayer](https://github.com/LetMeFly666/YuketangAutoPlayer) — 原始项目