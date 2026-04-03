## VRChat 表情轮盘

**什么你的vrchat发送不了emjoy表情了,你并不是唯一一个。**
或许你可以临时使用聊天框来替代

> [!IMPORTANT]
> 这只是一个随便写的小工具，它并不能解决你的问题，只是一个代替方案
> 我没有在它身上使用较多的时间，所以它的bug可能远比你想象中的多
> 这只是一个临时的解决方案！


VRCHAT表情轮盘（低配版），使用OSC协议将表情符号发送到游戏内的聊天框
![](imgs/1.png)
![](imgs/2.png)

使用`tkinter`制作UI,使用`python-osc`进行数据发送
仅支持Windows平台

## 下载
请前往Release

## 修改表情预设
修改`emjoy.py`的内容
``` python
emjoys = {
    #数字为页码
    0: {
        #第一个为UI显示的内容，第二个为实际发送的内容
        "😄": "😄",
        # ...
    }
}
```
构建exe
``` bash
pyinstaller -F -w -i icon/app.ico ui.py
```

**希望你的表情轮盘能尽早好起来**