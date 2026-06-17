
from selenium import webdriver
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.remote.webelement import WebElement
from typing import List
from time import sleep
import random
import os
import sys
import configparser



def create_config_template(config_path):
    """创建config.ini模板文件"""
    config = configparser.ConfigParser()
    config['Settings'] = {
        'headless': 'false',
        'debug': 'true',
        'course_url': 'https://在此填写你的课程URL',
        'cookie': '在此填写你的sessionid',
        'implicitly_wait': '10'
    }

    try:
        with open(config_path, 'w', encoding='utf-8') as f:
            f.write('; YuketangAutoPlayer 配置文件\n')
            f.write('; headless: 是否无窗口运行 (true/false)，首次使用建议false\n')
            f.write('; debug: 调试模式 (true/false)，首次运行建议true，会输出页面结构信息\n')
            f.write('; course_url: 你的课程地址，必须包含 https:// 协议头\n')
            f.write(';             例如: https://www.yuketang.cn/v2/web/studentLog/12345678\n')
            f.write('; cookie: 你的sessionid值，获取方式见README.md\n')
            f.write('; implicitly_wait: 元素查找超时时间(秒)，一般不需要修改\n\n')
            config.write(f)
    except Exception as e:
        print(f'创建配置文件失败: {e}')


def load_config():
    """从config.ini加载配置"""
    config = configparser.ConfigParser()

    # 优先从可执行文件所在目录查找config.ini（支持打包后的exe）
    config_path = os.path.join(os.path.dirname(os.path.abspath(sys.argv[0])), 'config.ini')

    if not os.path.exists(config_path):
        # 如果exe目录没有，尝试从当前工作目录查找
        config_path = os.path.join(os.getcwd(), 'config.ini')

    if not os.path.exists(config_path):
        # 如果config.ini不存在，创建模板
        print(f'未找到配置文件，正在创建模板: {config_path}')
        create_config_template(config_path)
        print('\n请编辑 config.ini 文件填写你的配置信息后重新运行程序')
        input('按回车键退出...')
        sys.exit(0)

    try:
        config.read(config_path, encoding='utf-8')
        print(f'成功加载配置文件: {config_path}')
        return config
    except Exception as e:
        print(f'读取配置文件失败: {e}')
        input('按回车键退出...')
        sys.exit(1)


# 加载配置
print('='*50)
print('YuketangAutoPlayer - 雨课堂视频自动播放器')
print('='*50)

config = load_config()

# 读取配置项
try:
    IF_HEADLESS = config.getboolean('Settings', 'headless', fallback=False)
    DEBUG_MODE = config.getboolean('Settings', 'debug', fallback=False)
    COURSE_URL = config.get('Settings', 'course_url', fallback='')
    COOKIE = config.get('Settings', 'cookie', fallback='')
    IMPLICITLY_WAIT = config.getint('Settings', 'implicitly_wait', fallback=10)
except Exception as e:
    print(f'\n配置文件格式错误: {e}')
    input('按回车键退出...')
    sys.exit(1)

# 验证配置
if not COURSE_URL or not COOKIE or '在此填写' in COURSE_URL or '在此填写' in COOKIE:
    print('\n错误: 检测到配置文件未正确填写!')
    print('请编辑 config.ini 文件，填写正确的 course_url 和 cookie')
    input('按回车键退出...')
    sys.exit(1)

print(f'\n配置信息:')
print(f'  无窗口模式: {IF_HEADLESS}')
print(f'  课程URL: {COURSE_URL[:50]}...' if len(COURSE_URL) > 50 else f'  课程URL: {COURSE_URL}')
print(f'  Cookie已配置: OK')
print('='*50 + '\n')


option = webdriver.ChromeOptions()

if IF_HEADLESS:
    option.add_argument('--headless')

driver = webdriver.Chrome(options=option)
driver.maximize_window()
driver.implicitly_wait(IMPLICITLY_WAIT)
IS_COMMONUI = False

def str2dic(s):
    d = dict()
    for i in s.split('; '):
        temp = i.split('=')
        d[temp[0]] = temp[1]
    return d


def setCookie(cookies):
    driver.delete_all_cookies()
    for name, value in cookies.items():
        driver.add_cookie({'name': name, 'value': value, 'path': '/'})


def ifVideo(div: WebElement):
    for i in div.find_elements(By.TAG_NAME, 'i'):
        i_class = i.get_attribute('class')
        if 'icon--suo' in i_class:  # 锁的图标，表明视频未开放
            return False
    
    if IS_COMMONUI:  # www.yuketang.cn，非grsbupt.yuketang.cn，属新版ui
        try:
            span = div.find_element(By.CSS_SELECTOR, 'span.leaf-flag')
        except:
            return False
        return '视频' in span.text.strip()
    
    try:
        i = div.find_element(By.TAG_NAME, 'i')
    except:
        return False  # 每个小结后面都存在空行<li>
    i_class = i.get_attribute('class')
    return 'icon--shipin' in i_class


def getAllvideos_notFinished(allClasses: List[WebElement]):
    driver.implicitly_wait(0.1)  # 找不到元素时会找满implicitly_wait秒
    allVideos = []
    for thisClass in allClasses:
        if ifVideo(thisClass) and '已完成' not in thisClass.text and '截止' not in thisClass.text:
            print(f'找到未完成的视频: {thisClass.text.strip()}')
            allVideos.append(thisClass)
    driver.implicitly_wait(IMPLICITLY_WAIT)
    return allVideos


def get1video_notFinished(allClasses: List[WebElement]):
    for thisClass in allClasses:
        if ifVideo(thisClass) and '已完成' not in thisClass.text and '截止' not in thisClass.text:
            return thisClass
    return None


homePageURL = 'https://' + COURSE_URL.split('https://')[1].split('/')[0] + '/'
if 'www.yuketang.cn' in homePageURL:
    IS_COMMONUI = True
# driver.get('https://grsbupt.yuketang.cn/')
driver.get(homePageURL)
setCookie({'sessionid': COOKIE})
driver.get(COURSE_URL)
sleep(3)
if 'pro/portal/home' in driver.current_url:
    print('cookie失效或设置有误，请重设cookie或选择每次扫码登录')
    driver.get(homePageURL)
    driver.find_element(By.CLASS_NAME, 'login-btn').click()
    print("请扫码登录")
    while 'courselist' not in driver.current_url:  # 判断是否已经登录成功
        sleep(0.5)
    print('登录成功')
    driver.get(COURSE_URL)


def change2speed2():
    speedbutton = driver.find_element(By.TAG_NAME, 'xt-speedbutton')
    ActionChains(driver).move_to_element(speedbutton).perform()
    ul = speedbutton.find_element(By.TAG_NAME, 'ul')
    lis = ul.find_elements(By.TAG_NAME, 'li')
    li_speed2 = lis[0]
    diffY = speedbutton.location['y'] - li_speed2.location['y']
    # ActionChains(driver).move_to_element_with_offset(speedbutton, 3, 5).perform()
    # ActionChains(driver).click().perform()
    # 我也不知道为啥要一点一点移动上去，反正直接移动上去的话，点击是无效的
    for i in range(diffY // 10):  # 可能不是一个好算法
        ActionChains(driver).move_by_offset(0, -10).perform()
        sleep(0.5)
    sleep(0.8)
    ActionChains(driver).click().perform()


def mute1video():
    is_muted = driver.execute_script('var v = document.querySelector("video"); return v ? v.muted : true;')
    if is_muted:
        return
    try:
        voice = driver.find_element(By.TAG_NAME, 'xt-volumebutton')
        ActionChains(driver).move_to_element(voice).perform()
        ActionChains(driver).click().perform()
    except Exception:
        driver.execute_script('var v = document.querySelector("video"); if (v) { v.muted = true; }')


def switchToContentIframe():
    """切换到学习内容的iframe"""
    # 先回到主文档
    driver.switch_to.default_content()

    # 查找所有iframe
    iframes = driver.find_elements(By.TAG_NAME, 'iframe')
    print(f'  找到 {len(iframes)} 个iframe')

    for i, iframe in enumerate(iframes):
        iframe_id = iframe.get_attribute('id') or ''
        iframe_src = iframe.get_attribute('src') or ''
        iframe_name = iframe.get_attribute('name') or ''
        print(f'  iframe[{i}]: id="{iframe_id}" name="{iframe_name}" src="{iframe_src[:60]}..."')

        # 尝试切换到每个iframe查找学习内容
        try:
            driver.switch_to.frame(iframe)

            # 检查iframe内是否有学习内容相关元素
            test_elements = driver.find_elements(By.CSS_SELECTOR, '.leaf-detail, .study-unit, [class*="chapter"], [class*="leaf"]')
            if test_elements:
                print(f'  [OK] 在iframe[{i}]中找到 {len(test_elements)} 个学习内容元素')
                return True

            # 没找到，切回主文档继续尝试下一个
            driver.switch_to.default_content()
        except Exception as e:
            print(f'  [X] 切换到iframe[{i}]失败: {e}')
            driver.switch_to.default_content()

    print('  [!] 未找到包含学习内容的iframe，将在主文档中查找')
    return False


def debugPageStructure():
    """调试函数：输出当前页面（或iframe内）的结构信息"""
    print('\n' + '='*50)
    print('【调试模式】正在分析页面结构...')
    print('='*50)

    # 输出当前所在的上下文
    try:
        # 尝试获取当前URL判断是否在iframe中
        current_url = driver.current_url
        print(f'\n当前URL: {current_url}')
    except Exception:
        pass

    # 查找所有可能的视频相关元素
    print('\n--- 查找视频/学习内容元素 ---')
    selectors = [
        ('.leaf-detail', '叶子详情'),
        ('.study-unit', '学习单元'),
        ('[class*="leaf"]', '包含leaf的元素'),
        ('[class*="chapter"]', '包含chapter的元素'),
        ('[class*="section"]', '包含section的元素'),
        ('li', '列表项'),
        ('i[class*="icon"]', '图标元素'),
    ]

    for selector, desc in selectors:
        try:
            elements = driver.find_elements(By.CSS_SELECTOR, selector)
            if elements:
                print(f'  [OK] {desc} ({selector}): 找到 {len(elements)} 个')
                for j, elem in enumerate(elements[:3]):
                    text = elem.text.strip()[:50] if elem.text else '(空)'
                    cls = elem.get_attribute('class') or '(无class)'
                    print(f'    [{j}] class="{cls}" text="{text}"')
        except Exception as e:
            print(f'  [X] {desc}: {e}')

    print('\n' + '='*50 + '\n')


def finish1video():
    # 切换到学习内容iframe
    iframe_found = switchToContentIframe()

    # 记录当前窗口数量
    original_window_count = len(driver.window_handles)

    if IS_COMMONUI:
        allClasses = driver.find_elements(By.CLASS_NAME, 'study-unit')
    else:
        allClasses = driver.find_elements(By.CLASS_NAME, 'leaf-detail')

    # 如果leaf-detail找不到，尝试其他选择器
    if not allClasses:
        print('  leaf-detail未找到，尝试其他选择器...')
        allClasses = driver.find_elements(By.CSS_SELECTOR, '[class*="leaf"], [class*="detail"], li')

    print(f'  找到 {len(allClasses)} 个待检查元素')
    print('正在寻找未完成的视频，请耐心等待')
    allVideos = getAllvideos_notFinished(allClasses)
    if not allVideos:
        print('  未找到未完成的视频')
        return False

    video = allVideos[0]
    video_text = video.text.strip()[:30] if video.text else '(未知)'
    print(f'  准备播放: {video_text}')

    # 滚动到视频位置并点击
    driver.execute_script('arguments[0].scrollIntoView({block: "center"});', video)
    sleep(0.5)
    if IS_COMMONUI:
        try:
            span = video.find_element(By.TAG_NAME, 'span')
            span.click()
        except Exception:
            video.click()
    else:
        video.click()

    print('正在播放...')

    # 等待页面响应（可能打开新窗口或在当前页面播放）
    sleep(3)

    # 判断是否打开了新窗口
    new_window_count = len(driver.window_handles)
    if new_window_count > original_window_count:
        # 打开了新窗口，切换到新窗口
        driver.switch_to.window(driver.window_handles[-1])
        print('  视频在新窗口中播放')
    else:
        # 没有新窗口，视频可能在当前页面或iframe中播放
        print('  视频在当前页面播放')

    # 等待视频元素加载
    video_found = False
    for attempt in range(3):
        try:
            WebDriverWait(driver, 10).until(
                lambda x: driver.execute_script('return document.querySelector("video");')
            )
            video_found = True
            break
        except Exception:
            if attempt == 0:
                driver.switch_to.default_content()
            elif attempt == 1:
                switchToContentIframe()
            sleep(2)

    if not video_found:
        print('  [X] 找不到视频元素，跳过此视频')
        if len(driver.window_handles) > original_window_count:
            driver.close()
            driver.switch_to.window(driver.window_handles[-1])
        else:
            driver.back()
        return True

    # 设置视频自动播放
    driver.execute_script('''
        var v = document.querySelector("video");
        if (v) {
            window._videoPlayInterval = setInterval(function() {
                if (v.paused) { v.play(); }
            }, 200);
            setTimeout(function() { clearInterval(window._videoPlayInterval); }, 5000);
        }
    ''')

    # 添加完成标记函数
    driver.execute_script('''
        window.addFinishMark = function() {
            var finished = document.createElement("span");
            finished.setAttribute("id", "LetMeFly_Finished");
            document.body.appendChild(finished);
            console.log("Finished");
        };
    ''')

    # 检测视频播放进度（多种完成条件）
    driver.execute_script('''
        var v = document.querySelector("video");
        if (v) {
            window._lastDuration = 0;
            window._progressInterval = setInterval(function() {
                var nowDuration = v.currentTime;
                var duration = v.duration;
                // 条件1: 视频回到开头（循环播放）
                if (nowDuration < window._lastDuration) {
                    window.addFinishMark();
                }
                // 条件2: 视频接近结尾（95%以上）
                if (duration > 0 && nowDuration >= duration * 0.95) {
                    window.addFinishMark();
                }
                // 条件3: 视频暂停且已播放超过95%
                if (v.paused && duration > 0 && nowDuration >= duration * 0.95) {
                    window.addFinishMark();
                }
                window._lastDuration = nowDuration;
            }, 200);
        }
    ''')

    # 防止视频暂停
    driver.execute_script('''
        var v = document.querySelector("video");
        if (v) {
            v.addEventListener("pause", function() { v.play(); });
        }
    ''')

    # 静音
    try:
        mute1video()
    except Exception as e:
        print(f'  静音失败: {e}')

    # 设置2倍速（先尝试原函数，失败则用JS）
    try:
        change2speed2()
    except Exception:
        try:
            driver.execute_script('var v = document.querySelector("video"); if (v) { v.playbackRate = 2.0; }')
        except Exception as e:
            print(f'  设置倍速失败: {e}')

    # 等待视频播放完成
    print('  等待视频播放完成...')
    check_count = 0
    while True:
        check_count += 1
        # 每30秒输出一次状态
        if check_count % 10 == 1:
            try:
                v = driver.execute_script('var v = document.querySelector("video"); return v ? {currentTime: v.currentTime || 0, duration: v.duration || 0, paused: v.paused} : null;')
                if v and v.get('duration') and v['duration'] > 0:
                    progress = (v['currentTime'] / v['duration'] * 100)
                    print(f'  正在播放 | 进度: {progress:.1f}% | {v["currentTime"]:.0f}s/{v["duration"]:.0f}s | paused: {v["paused"]}')
                else:
                    print(f'  视频加载中...')
            except Exception as e:
                print(f'  查询进度失败: {e}')

        # 检查是否完成
        try:
            finished = driver.execute_script('return document.querySelector("#LetMeFly_Finished");')
            if finished:
                print('  [OK] 视频播放完成，等待5秒...')
                sleep(5)

                # 关闭视频窗口（如果打开了新窗口）
                if len(driver.window_handles) > original_window_count:
                    driver.close()
                    driver.switch_to.window(driver.window_handles[-1])
                else:
                    # 视频在当前页面，返回上一页
                    driver.back()

                return True
        except Exception:
            pass

        sleep(3)

    return False


# 调试模式
if DEBUG_MODE:
    print('\n[!] 调试模式已开启')
    input('请先手动点击"学习内容"标签页，然后按回车继续...')
    switchToContentIframe()
    debugPageStructure()
    print('调试完成，请查看上方输出信息。')
    input('按回车继续自动刷课，或按 Ctrl+C 退出...')

def ensureStudyContentPage():
    """确保当前在学习内容页面"""
    try:
        tabs = driver.find_elements(By.XPATH, '//*[contains(text(), "学习内容")]')
        for tab in tabs:
            parent = tab.find_element(By.XPATH, '..')
            parent_class = parent.get_attribute('class') or ''
            if 'active' not in parent_class.lower():
                tab.click()
                sleep(2)
                print('已切换到"学习内容"标签')
                return
    except Exception:
        pass


while True:
    ensureStudyContentPage()
    sleep(1)
    result = finish1video()
    if not result:
        print('\n[DONE] 所有视频已播放完毕！')
        break
    print('\n--- 准备播放下一个视频 ---')
    driver.refresh()
    sleep(5)

driver.quit()
print('恭喜你！全部播放完毕')
sleep(5)