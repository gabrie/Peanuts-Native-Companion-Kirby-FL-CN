# 星之卡比 探索发现 下屏伴随程序（汉化版）

Peanuts Native / Eden Duo 双屏伴随程序，适配 Duo Lite Plus 4:3 下屏全屏（1280×960，Duo / Duo Lite 的 4:3 屏幕同样适用）。
游戏：Kirby and the Forgotten Land，TitleID `01004D300C5AE000`，游戏版本 1.1.0。
伴随程序版本 1.0.4，基于官方 igawa6/eden-duo-companions 1.0.0 适配汉化，并修复了原 companion 的几个 bug（见下）。

## 汉化说明

- 关卡名、区域名、任务、复制能力名与说明、扭蛋模型名、宝藏之路、城镇设施等动态文本，全部走游戏官方简体中文文本表（`msg/Kirby15/CN_Chinese/`），名词为官方译名（瓦豆鲁迪小镇、自然草原、硬币星、稀有石、设计图等逐个在官方表核对）。
- manifest 静态界面（小镇 / 当前 / 收藏 / 关卡 / 任务 / 模型 / 宝藏之路等）与模块硬编码界面字符串全部翻译，成品扫描无英文残留。
- 全屏布局：官方包 1240×1080 的布局等比缩到 1280×960 铺满下屏。

## 修复的原 companion bug

下面几处都是原 companion（官方 1.0.0）在本机上就存在的问题，不是汉化引入的；逐个写明根因和修法，代码修改在 `source/` 的补丁脚本和 `source/native/modules/` 的改过模块源码里。

### 1. 下屏不跟随游戏，一直停在「读取存档后开始」

- 现象：已经进关卡，下屏仍显示等待读取存档，小镇数据全是默认值，自动切页也不触发。英文适配版 1.0.1 时就已如此，只是布局正常、数据从未跟随过。
- 根因：模块读游戏内存的链路第二步就断了。第一步读 main 全局拿到 holder 成功，第二步读 `holder + 8` 拿 App 对象被宿主拒绝——App holder 对象落在宿主线程栈 / TLS 映射里（日志原文 `refused near 0x6dbac00000 [rw-p [anon:stack_and_tls:6057]]`），页面是 rw，但宿主的内核读（process_vm_readv）拒读这一页。于是 FindHeaps 每 tick 失败，存档树、场景堆、位置全拿不到，静默等待。官方包在 Thor 上测过能跟随，这台 Lite+ 上这页读不了。
- 诊断过程：先加诊断日志（1.0.3，标记 KFLDIAG），无进度时每约 10 秒把 FindHeaps 全链值（main_base、holder、app、seq、堆大小 / 基址、每步读成败）写进宿主日志；实机日志显示 `holder=6DBAC793B0 app=0`，配合宿主读统计定位到被拒的栈 / TLS 页。
- 修法（1.0.4）：模块读函数加 pipe 兜底读——宿主读被拒时，用 pipe 拷贝读同一进程内存（未映射地址返回 EFAULT 不崩），分块读写防堵。holder 链通了之后进度跟随恢复，实机确认基本 OK。诊断日志保留：无进度时多打一条 KFLDIAG2（pipe 读结果 + holder 所在 VMA 原文），pipe 兜底带来进度时打一条确认日志。

### 2. 中文字体三处问题（原模块字体管线对中文不通）

- 区域强制 STD：模块 `BuildFontAtlas(..., standard=true)` 强制 STD 区域字体，日文字体缺简体字形。修法：切 CHI 中文组合（`KirbyFont::SetRegion("CN_Chinese")`，standard 改 false），见 `source/patch_module.py`。
- 组合文件名对不上：模块只找 `<member>-Scalable.bin`（重返梦幻岛的命名），探索发现的组合文件叫 `<member>.bin`，找不到就没字体。修法：两种文件名都试，见 `source/patch_font3.py`。
- YAML 偏移口径不对：模块的 YAML 解析只认相对偏移，探索发现是 XBIN4 绝对偏移，解析不出字体组合。修法：加绝对偏移模式，按 XBIN4 标志（`s[6] == 4`）切换，见 `source/patch_yaml.py`。
- 另外：空白 glyph 继续找下一字体（日文字体声称有某码位却画不出简体字时，保留其 advance 兜底、让后面的字体试），见 `source/patch_font2.py`；图集按中文文本表与界面实际用字扩展，离线实测文本表全部 5162 个字符零缺字。

## 安装

还原成品包后，把 zip 放到掌机 `Download/Companion/`，在 Peanuts 里点 Install 安装：

```sh
cat 01004D300C5AE000-KirbyAndTheForgottenLand-1.0.4.dsmod.zip.b64.part0 | base64 -d > 01004D300C5AE000-KirbyAndTheForgottenLand-1.0.4.dsmod.zip
```

成品包：`01004D300C5AE000-KirbyAndTheForgottenLand-1.0.4.dsmod.zip`，676151 字节，sha256 `1374988f5caac9575dbf487854d40dc003332eab901e1057195cd97827232e31`。

## 源码说明

`source/` 是这次全部代码修改的补丁脚本与打包 / 构建脚本：

- `adapt.py`：官方包布局等比缩到 1280×960 全屏。
- `patch_module.py`：文本表切官方简中、硬编码界面翻译、CHI 字体区域、图集按中文用字扩展。
- `patch_font2.py` / `patch_font3.py` / `patch_yaml.py`：上面字体三处修复。
- `terms.py` / `msbt.py`：官方中文文本表核对工具。
- `package.py` / `build.sh`：打包与模块构建。

改过的模块源码已随附在 `source/native/modules/`（相对官方 igawa6/eden-duo-companions 最新源码，只附改过的文件，未整树随附）：

- `01004D300C5AE000.cpp`：跟随修复（pipe 兜底读 + KFLDIAG / KFLDIAG2 诊断日志）、文本表切官方简中。
- `kfl_data.h` / `kfl_view.cpp` / `kirby_assets.cpp`：中文文本表路径与界面翻译相关改动。
- `kirby_font.cpp`：字体三处修复（CHI 区域、组合文件名两种都试、YAML XBIN4 绝对偏移、空白 glyph 兜底、图集扩展）。
- `lz4frame.h`：构建时补入的 LZ4 frame 头文件（BSD 2-Clause，Yann Collet），官方源码树里没有这份。

## 许可

GPL-3.0，见 LICENSE。基于 igawa6/eden-duo-companions 官方包修改。


## 完整源码重建（2026-12-24）

此前本地源码文件夹已删，仓库只有成品包和部分改动记录。现按官方源码
（igawa6/eden-duo-companions 基线 `14e09fb`，与交付版 1.0.4 的官方基线一致）
加本汉化/适配改动记录重建完整源码：`source/` 下含 `native/`、`tools/`、
`packages/KirbyAndTheForgottenLand/`、`docs/`，只收源码、不收编译过程文件。
构建命令见 `source/BUILD.md`，克隆后按命令可直接编译出 `01004D300C5AE000.so`（已实测）。
重建产物功能与交付版一致，逐字节不保证相同。
Ubuntu 本地源码文件夹与本仓库 main 一致。
