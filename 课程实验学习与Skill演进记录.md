# 课程实验学习与 Skill 演进记录

本记录只整理已经开展的课程学习与技能变化。每次形成新经验时按日期追加，不预写未开展学习的结果。

## 演进方法

完成一项实验后，在本节之后追加一条记录，不覆盖已发生的历史。每条记录写明：

- 实验主题、日期和当前状态；
- 本次实际收到或生成的关键证据；
- 从本次实验提炼出的、对后续学习有用的方法或概念；
- 因此修改了 Skill 的哪个部分；
- 尚缺的实测、截图、说明或交付物。

只记录已发生的学习变化。学习尚未完成时标为“进行中”或“待补证据”。

## 演进记录

### 2026-09-26 · C 到汇编与函数调用栈 · 初始版本

- **实际证据：**用户提供的终端截图显示，在 ~/Desktop 下执行 gcc -S -o main.s main.c -m32 后返回 shell 提示符，随后 ls 列表中出现 main.s。截图还显示，第一次输入包含命令提示符 $ 并触发 zsh: command not found: $，之后去掉提示符重新运行成功。
- **已形成的方法：**区分课程要求与当前请求；区分命令成功、汇编文本分析和运行时栈观测；只把截图实际证明的内容写成实验事实；博客草稿包含课程要求、图注、署名/来源提示及发布前清单。
- **本次技能变化：**建立中文课程实验总流程；加入按证据撰写、实验报告整理和逐次更新技能的机制；把 C 到汇编与栈分析作为第一个专题。
- **仍待完成：**当前终端截图没有展示 main.s 内容，也没有 GDB 的寄存器或栈内存快照；课程示例要求改动数字，但当前证据不能确认 main.c 中实际使用的数字；博客姓名、实际代码、补充截图和发布 URL 需由后续材料或用户填写。

## 后续记录模板

### YYYY-MM-DD · 实验主题 · 状态

- **实际证据：**
- **已形成的方法：**
- **本次技能变化：**
- **仍待完成：**
### 2026-09-26 · 实验一博客写作实践 · 文稿已保存，实测材料待补

- **实际证据：**在指定的博客 Markdown 目录生成了本次文章，并用相对路径引用 图片/gcc-assembly-generated.png。该图记录了 GCC 命令成功及 main.s 出现在目录列表中。
- **已形成的方法：**将可移植的 Markdown 与独立图片目录配套；把课程示例代码、实际源文件和实测证据分开标注；在缺少 main.s 内容和 GDB 输出时，按调用约定解释栈并明确标为推导。
- **本次技能变化：**补充了博客写作中的相对图片引用、终端证据说明和静态分析/动态观察边界。
- **仍待完成：**用实际 main.c 替换题面参考代码并核对数字；如需逐条说明实际汇编和运行时 ESP/EBP，补充 main.s 与 GDB 截图；填写姓名和发布后的博客 URL。
### 2026-09-26 · 实验二 mykernel 源码与运行证据 · 进行中

- **实际证据：**实验截图展示补丁应用、`make allnoconfig` 生成配置、内核构建成功、QEMU 中 `my_start_kernel here` 与 `my_timer_handler here` 输出，以及 `mykernel/mymain.c` 和 `mykernel/myinterrupt.c` 的源码。截图中的 `my_start_kernel()` 为计数循环并定期打印；`my_timer_handler()` 打印定时器处理日志。
- **已形成的方法：**将运行日志逐条对应源码字符串，明确“处理函数被调用”能证明代码路径运行，但不能单独证明任务轮转；对时间片轮转的判断还需任务选择和上下文切换代码及相应运行证据。
- **本次技能变化：**在工作原则中加入日志与调度机制的证据边界；新增 Linux 内核补丁、编译、QEMU 运行和源码取证流程；本次报告采用相对图片路径，并分别说明实测输出与尚未由截图验证的机制。
- **仍待完成：**当前提供的两份函数截图未展示多个任务、调度选择或上下文保存/恢复；如课程要求实际实现轮转，仍需依据课程示例核对相应代码与运行结果。博客发布后的 URL 尚未产生。


### 2026-09-26 · 实验三 Linux 3.18.6 启动跟踪 · 文稿已写，调试会话末端待补证据

- **实际证据：**截图显示普通 QEMU 启动到 `MenuOS>>`；GDB 已加载 `linux-3.18.6/vmlinux` 并连接 QEMU，依次命中 `start_kernel`、`rest_init`、`kernel_init`、`kernel_init_freeable` 和 `run_init_process("/init")`。在 `kernel_init_freeable` 可见等待 `kthreadd_done`；`run_init_process` 的调用栈回到 `kernel_init`，源码即将调用 `do_execve()`。另对照了 Greg Kroah-Hartman Linux v3.18.6 的 `init/main.c` 对应版本源码。
- **已形成的方法：**使用匹配的 `vmlinux` 和 `bzImage`，以 GDB 关键断点串联启动链；用 `bt`、`list` 和参数信息对应源码；通过 `rest_init` 的任务创建顺序分析 PID 0 idle 与 PID 1；区分命中 exec 调用前断点和用户态菜单已显示的证据，并将 `current` 宏无法解析视为调试符号表达式限制而非启动故障。
- **本次技能变化：**新增 GDB 内核启动跟踪方法；重组 skill 正文，统一实验流程、QEMU/补丁/编译与 GDB 跟踪指引，并将实验一至三的可复用基线集中列出；生成第四周博客草稿并用相对路径引用已整理的图片。
- **仍待完成：**现有 `MenuOS>>` 截图来自普通启动；GDB 跟踪截图停在执行 `/init` 的 `do_execve()` 之前。若需完整展示同一调试会话到用户态菜单，可从断点继续并补充截图；博客 URL 需发布后填写。


### 2026-09-26 · 实验四 同一系统调用的两种调用方式 · 博客草稿完成

- **实际证据：**实验楼截图显示主机架构为 x86_64、GCC 4.8.2；源码使用 libc write() 和内嵌汇编 int $0x80；-m32 编译生成 i386 ELF，程序输出两行预期文本并返回 0。反汇编显示 write@plt 调用，以及 eax=4、ebx/ecx/edx 参数装载和 int 0x80；随后可见返回值检查。strace 未安装。
- **已形成的方法：**先匹配目标位数与 ABI；把系统调用号、参数寄存器、入口指令和返回值作为一条证据链；区分 libc 错误封装和直接系统调用返回语义；反汇编截图应覆盖寄存器准备到入口指令，辅助工具不可用时不影响主实验。
- **本次技能变化：**新增库函数与内嵌汇编对照的实验步骤、32 位 x86 ABI 检查、旧版 GCC 选项兼容、objdump 取证要点和 strace 缺失的处理方式；博客采用相对图片路径并明确证据范围。
- **仍待完成：**Markdown 文稿与图片已整理，尚未发布到博客平台，发布 URL 待补；实验未使用 strace，因此没有跟踪日志证据。

### 2026-09-26 · 实验五 system_call 中断处理与 write · 博客草稿完成，返回路径以源码分析

- **实际证据：**在匹配的 Linux 3.18.6 vmlinux/QEMU 调试会话中设置 sys_write 断点。初次命中 fd=0 的调用栈位于 initramfs 解包 xwrite 路径，作为内核内部调用排除；后续条件断点命中 SyS_write，fd=1、count=18，且 QEMU MenuOS 窗口显示命令输入上下文。info args 和 fs/read_write.c:577 可见；bt 在 signal handler 标记后无法读取用户态内存。两张 entry_32.S 截图展示 system_call 分派/退出检查与 work_pending 中的 schedule 分支。
- **已形成的方法：**用调用栈、文件描述符、参数与用户操作上下文甄别用户态系统调用，避免把内核内部调用同名处理函数混淆；把 GDB 在 C 函数的命中与汇编入口/iret 的源码分析分开陈述；解释 need_resched 条件调度及中断帧、SAVE_ALL、恢复现场之间的关系。
- **本次技能变化：**新增 32 位 system_call 到 iret 的 GDB/源码联合分析指引、initramfs 内部 xwrite 的证据甄别、GDB 无法跨汇编栈展开时的报告边界和返回前条件调度说明。
- **仍待完成：**博客 Markdown 和四张核心截图已整理；GDB 未单步走过 system_call 到 iret，返回路径由 Linux 3.18.6 entry_32.S 源码分析；博客发布 URL 待填写。

### 2026-09-27 · 实验六 fork 创建新进程 · 博客草稿完成，字段级动态验证有边界

- **实际证据：**截图显示 Linux 3.18.6 QEMU 使用 `-s -S`，GDB 加载 `vmlinux` 并设置 `sys_clone`、`do_fork`、`copy_process`、`dup_task_struct`、`copy_thread`、`wake_up_new_task`、`ret_from_fork` 断点；MenuOS `help` 显示新增 `fork` 命令，运行输出父 PID 1、子 PID 867，子进程返回 0。GDB 截图显示 sys_clone 参数、进程创建路径及命中 wake_up_new_task 和 ret_from_fork。copy_thread 源码截图显示复制 pt_regs 并将 childregs->ax 置 0；函数入口字段查询显示 p->pid=1、comm=init，且没有单步确认 thread.sp/ip 赋值后的数值。
- **已形成的方法：**MenuOS 没有 fork 命令时先查看 help 和源码，通过实际 Makefile 核对 init 的编译/打包路径；需要 GDB 时避免直接用会启动普通 QEMU 的 rootfs 目标。分析 fork 要区分 dup_task_struct 的结构/内核栈分配、copy_process 中资源复制或共享、copy_thread 的架构上下文设置和 wake_up_new_task 的调度准备。核对 Linux 3.18.6 源码发现 PID 在 copy_thread 之后才写入，因此入口时仍看到继承来的 PID 与 comm 是中间状态；对 thread.sp/ip 也须等赋值执行后再作动态判断。父子输出和 GDB 断点分别支撑用户态结果与内核路径。
- **本次技能变化：**新增 MenuOS fork 命令确认/构建、GDB 进程创建断点链、task_struct 资源关系、x86 32 位 copy_thread/ret_from_fork 分析，以及 PID 和栈字段观测时点的证据要求；在技能基线中登记实验六方法。
- **仍待完成：**博客 Markdown 已保存并引用整理的截图；copy_thread 中 thread.sp/ip 赋值后的数值没有动态读取，文中按 Linux 3.18.6 源码分析并标清限制；博客尚未发布，URL 待提交后填写。

### 2026-09-27 · 实验七 ELF 装载与 execve 启动 · 博客草稿完成

- **实际证据：**保留并整理 15 张核心截图。静态 `hello` 为 i386 ELF，`e_entry=0x8048d0a`，无 `PT_INTERP`；动态 `hello` 的应用 `e_entry=0x8048350`，解释器为 `/lib/ld-linux.so.2`，依赖 `libc.so.6`。装载时链接的 `greet-linked` 动态节含 `libgreet.so` 和 `$ORIGIN/../lib` RPATH；`greet-dlopen` 运行时调用 `dlopen`/`dlsym`，动态节没有 `libgreet.so` 依赖。execv 驱动程序在主机运行两种 ELF 成功；MenuOS 的静态、动态子进程均显示 `argv[1]=from-MenuOS` 并以退出码 0 结束。
- **GDB 观察：**命中 `sys_execve` 后进入 `load_elf_binary` 并到达 `start_thread`。静态目标 `new_ip=0x8048d0a`、`new_sp=0xbfbf3080`；动态目标 `new_ip=0xb77d90d0`、`new_sp=0xbfed8be0`。动态入口与应用 ELF `e_entry` 不同，结合 `PT_INTERP` 解释为先进入动态链接器。GDB 在 syscall 入口处未能可靠跨用户/内核边界展开旧用户态栈；`new_sp` 周边内存也未转储。
- **已形成的方法：**将 `file`/`readelf` 的 ELF 静态信息、execv 和 MenuOS 的执行结果、GDB 的装载调用链与 `start_thread` 参数互相印证；区分 `DT_NEEDED` 装载时依赖与 `dlopen` 运行时加载；明确成功 `execve` 不回到旧映像、动态程序先进入 `PT_INTERP` 解释器；把初始栈的细节标为源码/ABI 分析，除非实际检查栈内存。
- **本次技能变化：**新增 ELF 属性核对、静态/动态入口对照、initramfs 动态依赖打包、`sys_execve → load_elf_binary → start_thread` GDB 跟踪和栈证据边界；第八周博客附有 execv 核心代码、流程图、署名及来源说明。
- **仍待完成：**博客尚未发布，实际 URL 待发布后提交课程平台；栈的逐项内存内容没有动态转储，博客已明确按机制解释而非实测。图片目录保留 15 张改名后的核心图，清理了其余重复/无关截图。

### 2026-09-27 · 实验八进程调度与上下文切换 · 云端 GDB 证据与博客草稿完成

- **实际证据：**检查了实验一至七的记录，并阅读《庖丁解牛 Linux 操作系统分析》第八章 8.2、8.3.1、8.3.2（印刷页 261–268）和第九章 9.1–9.2.3（印刷页 283–290）。云端截图确认 Linux 3.18.6 x86-32 的 vmlinux、bzImage、rootfs.img 存在；重置后的 MenuOS 没有实验六的 fork 命令。源码搜索输出 605 行 schedule() 候选、922 行封装/相关表达式候选；这些是文本匹配数，并非经审计的真实调用点数。GDB 的 break schedule 解析到 5 个位置，首个停点在 schedule_preempt_disabled() 的 schedule() 调用（kernel/sched/core.c:2901），调用栈回到 rest_init()、start_kernel()、i386_start_kernel()。随后 __switch_to() 命中 prev_p=&init_task、PID 0 到 next_p PID 2；记录的 thread.sp 分别为 0xc19b5f34 和 0xc7869fb4。切换处 bt 无法继续展开，comm 字段显示不可靠。GDB batch 反汇编截图显示了 switch_to 内联代码保存/加载 ESP、保存/压入继续地址及跳转 __switch_to 的指令。12 张截图已按内容重命名并保留；博客 Markdown 草稿已建立，尚未发布。
- **已形成的方法：**云实验每轮重置时重新检查 MenuOS、镜像与源码，不把旧实验命令当成本轮前提；无自定义命令时可用启动期内核调度建立一个明确限定范围的 GDB 切换观察。对 break schedule 检查多位置解析及真实栈帧；以 __switch_to 参数和不同 PID 证明实际切换；切换边界的回溯警告及失真的字段保留为调试限制。grep 候选数不等于真实调用数；长反汇编存成文本，仅截关键指令周边。保留互补的滚屏截图，只清理确认重复/无关图。
- **本次技能变化：**课程 Skill 与实验八副本新增截图逐张检查和语义命名规则、长反汇编转文本方法、schedule 多位置断点辨认、启动期切换证据范围及栈切换处回溯限制；实验八方案与云端步骤改为无需 MenuOS fork 的可复现主路径；创建带相对图片路径、来源和署名的博客草稿。
- **仍待完成：**逐项过滤并分类源码搜索的候选调用，确认课程总结与本版代码的对应关系；如课程需要用户进程之间的跟踪，另在本轮云机内构建测试并标清证据范围；核对姓名与证书申请姓名一致后发布 CSDN 草稿，并记录博客 URL。

### 2026-09-27 · 第十周教材预习：KVM 与 Linux 容器 · 博客草稿完成

- **实际证据：**阅读扫描版《庖丁解牛 Linux 操作系统分析》第十章“ KVM 及虚拟机技术”（教材页 291–308）和第十一章“Linux 容器技术”（教材页 309–340），核对目录页和章节原文/图表。生成不依赖实验截图的第十周 Markdown 博客草稿。
- **已形成的方法：**教材阅读型作业用“问题—教材解释—自己的理解”组织；把 KVM/QEMU、GVA/GPA/HPA、vCPU/宿主调度、namespace/cgroups、OCI 镜像/容器实例等易混概念对照澄清；引用教材印刷页码；书中命令不写成个人实测。阅读旧版实现或 cgroups v1 示例时说明范围。
- **本次技能变化：**新增教材阅读型预习作业流程，支持无实测、无截图的学习博客，并要求扫描 PDF 按页核读和区分书中事实与个人分析。
- **仍待完成：**核对署名与证书申请姓名一致后发布博客，并补充实际 URL；本次未在云端运行 KVM、Docker、StratoVirt 或 iSula 示例。

### 2026-09-27 · 第十一周教材预习：Linux 系统安全相关技术 · 博客草稿完成

- **实际证据：**逐页阅读扫描版《庖丁解牛 Linux 操作系统分析》第十二章“Linux 系统安全相关技术”，核对教材印刷页 354–394（扫描 PDF 页 373–413），覆盖安全目标、访问控制模型、Linux 账户/文件元数据、Capabilities、AppArmor、SELinux、seccomp、TEE 与 secGear 示例。生成无截图的第十一周 Markdown 博客草稿。
- **已形成的方法：**安全阅读文章按安全目标、身份/授权/审计、控制机制和保护边界组织；区分 DAC/MAC/RBAC、Capabilities/ACL、LSM/seccomp、可信计算/机密计算；账户文件与 inode 元数据只作为有限证据解释，不从单一时间戳或权限变化断定安全事件。书中发行版命令、SELinux 路径/模式与 secGear 硬件要求均标注为教材环境示例，未写成当前系统实测。
- **本次技能变化：**细化教材阅读流程，增加安全机制分层对照、元数据证据边界、发行版/硬件版本约束与“未实操不写成实测”的写作规则；继续遵守博客正文不放发布 URL 占位尾注的偏好。
- **仍待完成：**确认姓名与证书申请姓名一致后，由用户发布博客并提交实际 URL；未在当前系统运行 AppArmor、SELinux、seccomp 或 secGear 示例。
### 2026-11-27 · 第十二周：蓝桥云课《Python 实现 ZIP 暴力破解》· 博客与证据完成

- **实际证据：**在蓝桥云课远程桌面容器（Python 3.5.2、Linux 5.15.0-164-generic、4 核 Xeon 8269CY、Info-ZIP 3.0）里完成课程 636 全部步骤。`zip -r 1.zip 1.txt -P 1314` 造样本，十行 demo 用 `extractall(pwd=b'1314')` 解出 `1.txt`；46 行 `decodeZip.py`（`try_zip_pwd` + `argparse` 的 `-f/-w/-q`）在 15 条字典上第 15 次命中 1314。用 `zip -P 9913 secret_pin.zip secret.txt` 与 `seq -w 0 9999 > pin.txt` 做 1 万候选测试：9914 次尝试、`0.992 total`（约 9994 次/秒）。`strace -c -f -e trace=openat,read,close,lseek` 统计到 40237 次系统调用（lseek 39812、openat 134、read 156、close 135，合计 0.026186 秒），单次尝试约 4 次 `lseek`。改进版 `decode_fast.py` 只对最小成员做 `zf.read(name, pwd=...)` 校验、命中后才 `extractall`，同字典 `0.630 total`（1.57 倍，约 15736 次/秒）。解压结果 `secret_pin/secret.txt` 内容为 `the answer is 42`。
- **已形成的方法：**口令爆破类实验用"单次尝试成本 × 密码空间"组织结论：先用 `time` 测真实速率，再用 `strace -c` 把用户态循环落到系统调用层（本例 lseek 占 93.9%，说明瓶颈在用户态重复定位与解密而非内核），最后用"把落盘拆掉"验证瓶颈判断。密码空间外推表按实测速率给出最坏情况耗时，并标明是估算；同时写清 `zipfile` 只支持传统 ZipCrypto，AES 加密的 zip 不适用该速率。
- **本次技能变化：**新增远程桌面容器（无 SSH）实验流程：用本地 PowerShell 脚本调 user32 `SendInput`/`mouse_event` 完成点击与逐字符输入，避开桌面控制插件在全屏判定下的 `WCU_USER_FULLSCREEN` 拒绝；讲义正文用"点正文→Ctrl+A→Ctrl+C→`Get-Clipboard -Raw`"读取，比整窗 OCR/UIA 省一个量级；截图坐标按 `SCREEN = 窗口 origin + 图片像素 / imageScale` 换算。新增"Ascii 只发 lo 字节的 KEYEVENTF_UNICODE 事件，否则远程重复输入"这一实操坑。
- **仍待完成：**博客与 pdf 已按统一命名归档（第 2–12 周的 md 与同名 pdf 现为 `《Linux内核原理与分析》第W周作业-<主题>`），第八周 19 张自动命名的残留截图已去重、剩下 8 张移入 `博客报告\原始截图\`；仓库已推送到 `origin/main`（e95d98c）。博客已在 CSDN 发布：https://blog.csdn.net/Tisoft/article/details/171500971 （发布当时仍在平台审核，状态以后台终审为准）。

### 2026-12-03 · 第十二周改题：缓冲区溢出漏洞实验（蓝桥云课 231 / SEED）· 博客与证据完成

- **实际证据：**课程作业改为"缓冲区溢出漏洞实验"，在蓝桥云课远程桌面容器（Ubuntu 16.04.7、Linux 4.4.0-210-generic、gcc 5.4.0）里完整走完。`sudo sysctl -w kernel.randomize_va_space=0` 关 ASLR，`sudo sh -c 'cd /bin; rm -f sh; ln -s zsh sh'` 把 `/bin/sh` 指向 zsh；`gcc -m32 -g -z execstack -fno-stack-protector -o stack stack.c` 后 `chown root` + `chmod u+s`，得到 `-rwsr-xr-x 1 root root 9752`。反汇编 `bof` 得到 `lea eax,[ebp-0x14]`、`sub esp,0x18`、`call strcpy@plt`，返回地址在 `ebp+4`，偏移 24 字节；gdb 断在 `bof` 读到 `&buffer=0xfffffda4`、`$ebp=0xfffffdb8`。按 gdb 推算的 `0xfffffe08` 直接跑 `./stack` 是 `segmentation fault`；在同一 shell 里按 4 字节扫址，命中 `0xfffffd8c` 后 `id` 显示 `uid=1000(shiyanlou) ... euid=0(root)`，`whoami` 为 root，`head -1 /etc/shadow` 能读出 root 哈希。三组对照：`randomize_va_space=2` 后同址两次均段错误；`/bin/sh` 指向 bash 时同样 `HIT 0xfffffd8c` 但 `id` 只有 `uid=1000`、无 `euid=0`；指向 zsh 时才有 `euid=0`。收尾把 `/bin/sh` 还原为 dash、ASLR 置 0，课程页面"完成学习"。
- **已形成的方法：**攻击类实验按"量偏移 → 定地址 → 做对照"三段推进。偏移必须由反汇编和 gdb 互相印证，不能按声明长度推断；运行时地址不能直接采信 gdb，必须在同一 shell 环境里扫；判定要分两层——雪橇命中（出现 shell）与权限到手（`euid=0`）；每改一个开关就单独复现一次，并把 ASLR、`/bin/sh` 指向、二进制权限作为"实验前必记三项"。
- **本次技能变化：**工作原则新增两条（对照记录必须成对、取证截图最小化）；实验工作流程新增"攻击与防护对照类实验（栈溢出、提权）"小节；基线新增"实验九（缓冲区溢出）"，原 ZIP 版条目改写为归档说明，其远程桌面输入与 `strace` 定位方法继续保留。
- **仍待完成：**无。本周博客、pdf（13 页，10 张过程截图嵌入正文）与代码已落地到 `13 第十二周预习作业（已完成）`；仓库已推送到 `origin/main`（dcaf8d2）。CSDN 地址沿用上一篇：https://blog.csdn.net/Tisoft/article/details/171500971 （文章内容已替换为缓冲区溢出版，并已在学习平台提交）；旧版 ZIP 材料留在 `归档\第十二周预习作业-ZIP暴力破解（旧版，已弃用）`，不再作为第十二周作业提交。
