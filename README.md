# YuketangAutoPlayer（新版适配）

本脚本为适配新版雨课堂界面的自动刷课工具，改进自 [LetMeFly666/YuketangAutoPlayer](https://github.com/LetMeFly666/YuketangAutoPlayer)。

> 前置步骤（ChromeDriver 下载与配置等）可参考原项目：https://github.com/LetMeFly666/YuketangAutoPlayer

## 改进内容

- **适配新版雨课堂 UI**：支持 `www.yuketang.cn` 新版页面结构（`study-unit` / `leaf-flag` 等新选择器）
- **配置文件化**：所有参数通过 `config.ini` 管理，无需修改代码
- **自动创建配置模板**：首次运行自动生成 `config.ini` 并提示填写
- **iframe 自动检测**：自动切换到包含学习内容的 iframe
- **调试模式**：开启后输出页面结构信息，便于排查新版页面适配问题
- **Cookie 失效检测**：自动检测 Cookie 是否过期，失效时提示扫码登录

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
course_url = https://www.yuketang.cn/v2/web/studentLog/你的课程ID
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

## License

MIT
