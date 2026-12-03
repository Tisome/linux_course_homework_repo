# 用 Python 撬开一个忘记密码的 ZIP

**课程：**《Linux内核原理与分析》
**实验：**第十二周作业（蓝桥云课《Python 实现 ZIP 暴力破解》）
**姓名：**叶丁再
**学号：**20262809
**日期：**2026 年 11 月 27 日

## 一、这件事难在哪

忘掉一个 zip 的密码，能想到的办法只有两条：已知明文攻击和暴力破解。已知明文攻击要求手上先有一份"压缩包里肯定存在的内容"，门槛看不见但在那儿；暴力破解则简单粗暴——把候选密码一个一个试过去，试对了就停下。它不聪明，可它是唯一不依赖额外线索的办法，所以值得亲手写一遍。

这次实验要回答的问题很具体：

1. Python 的 `zipfile` 到底怎么用密码解压，密码错了它怎么报错？
2. 一个"试密码"的循环要写多少行，才能变成一个命令行工具？
3. 一秒能试多少个密码？这个数字决定了多大的密码空间是"打得开"的。
4. 这些尝试在操作系统里是什么样子——用户态在循环，内核在干什么？

## 二、实验环境

实验在蓝桥云课的远程桌面里做，环境是 Ubuntu 容器：

```text
Python 3.5.2
Linux 6b098e524fc6def9c7025b8c 5.15.0-164-generic #174-Ubuntu SMP x86_64 GNU/Linux
nproc = 4
Intel(R) Xeon(R) Platinum 8269CY CPU @ 2.50GHz
Mem: 15720 MB total
Info-ZIP 3.0 (July 5th 2008)
```

内核 5.15、容器里 4 个核，`strace` 不在预装列表里，用 `sudo apt-get install -y strace` 装上了（容器内 sudo 免密）。课程五个小节（实验介绍、实验原理、实验步骤、实验总结、参考文献）按顺序走完并提交，环境计时从 59:59 开始，收尾时剩 34 分钟。

![实验环境的版本与硬件信息](图片/01-实验环境信息.png)

## 三、先用十行代码把加密 zip 解开

先造样本，密码设成 1314：

```bash
mkdir -p ~/Code/deZip && cd ~/Code/deZip
echo hello-zip-demo > 1.txt
zip -r 1.zip 1.txt -P 1314
```

`zipfile.ZipFile.extractall(path=None, members=None, pwd=None)` 的三个参数里，`pwd` 要的是 `bytes`，不是 `str`——这是第一个容易踩的坑。解压脚本：

```python
import zipfile

try:
    with zipfile.ZipFile('1.zip') as zFile:
        zFile.extractall(path='./', pwd=b'1314')
        print('Extract the Zip file successfully!')
except Exception as e:
    print('Extract the Zip file failed!', e)
```

跑之前把 `1.txt` 删掉，跑完再看它是不是被重新解出来：

```bash
rm -f 1.txt && python3 demo.py && ls -l && cat 1.txt
```

输出里 `1.txt` 的时间戳变成了解压时刻，内容还是 `hello-zip-demo`。密码对了，`extractall` 正常返回；密码错了，它会抛 `RuntimeError: Bad password for file '1.txt'`——这个异常就是后面"判断密码对不对"的全部依据。

![demo.py 解压带密码的 zip 成功](图片/02-demo解压加密zip成功.png)

## 四、把"猜密码"写成程序

一次性写死密码没有意义，要把密码变成参数。命令行解析用 `argparse`，两个参数：`-f` 指定 zip，`-w` 指定密码字典。

核心仍然是"用这个密码解一次压"，只是每次的密码来自字典文件的一行。这里有个细节：`f.readlines()` 读出来的每一行都带着行尾的 `\n`，不 `strip` 掉的话，`b'1314\n'` 永远不等于真实密码，程序会把整本字典试完还找不到。

```python
def try_zip_pwd(zip_file, password, save_path, quiet=False):
    try:
        zip_file.extractall(path=save_path, pwd=password.encode('utf-8'))
        print('[+] success, password: %s' % password)
        return True
    except Exception:
        if not quiet:
            print('[-] failed, password: %s' % password)
        return False
```

整合后的脚本 46 行（完整代码随作业提交，见 `代码/decodeZip.py`），比课程给的示例多了一个 `-q`，命中前不打印失败行——字典一大，逐行打印本身就会拖慢程序，还会把终端刷满。

```python
def main():
    args = build_parser().parse_args()
    target_dir = join(dirname(args.zfile), splitext(basename(args.zfile))[0])
    os.makedirs(target_dir, exist_ok=True)
    tried = 0
    with zipfile.ZipFile(args.zfile) as zf, open(args.pwd_file) as f:
        for line in f:
            pwd = line.rstrip('\n')
            tried += 1
            if try_zip_pwd(zf, pwd, target_dir, args.quiet):
                print('[+] total attempts: %d' % tried)
                return 0
    print('[-] all %d candidates failed' % tried)
    return 1
```

`-h` 的输出说明参数解析确实生效了：

![decodeZip.py 的 argparse 帮助信息](图片/03-argparse帮助信息.png)

## 五、15 条字典命中 1314

字典里放 15 个常见弱口令，真密码藏在第 15 行：

```bash
python3 decodeZip.py -f 1.zip -w pwd.txt
```

前面 14 行全是 `[-] failed`，第 15 行变成 `[+] success, password: 1314`，最后一行 `[+] total attempts: 15`。程序停在这里，没有继续读字典——`break` 是靠 `return 0` 提前退出实现的。

![字典爆破命中 1314](图片/04-字典爆破命中1314.png)

## 六、扩到 1 万个候选

15 条字典看不出速度，换成 4 位数字的全集：

```bash
printf 'the answer is 42\n' > secret.txt
zip -P 9913 secret_pin.zip secret.txt
seq -w 0 9999 > pin.txt          # 0000 到 9999，共 10000 行
time python3 decodeZip.py -q -f secret_pin.zip -w pin.txt
```

结果：

```text
[+] success, password: 9913
[+] total attempts: 9914
python3 decodeZip.py ...  0.64s user  0.02s system  66% cpu  0.992 total
```

1 万个候选、命中在 9914 位、实际耗时 0.992 秒，也就是一万次尝试/秒。4 位数字 PIN 这种"看起来有 10000 种可能"的东西，在这个速率下不到一秒就没了。

![四位 PIN 爆破的命中位置与耗时](图片/05-四位PIN爆破与耗时.png)

解出来的文件也对得上：

![解压出的 secret.txt 内容](图片/07-解压结果验证.png)

## 七、这些尝试在内核里长什么样

用户态在跑一个 `for` 循环，但每次"试一个密码"都要落到内核：定位文件、读一段密文、解密、校验。用 `strace` 统计这几类系统调用：

```bash
strace -c -f -e trace=openat,read,close,lseek python3 decodeZip.py -q -f secret_pin.zip -w pin.txt
```

```text
% time     seconds  usecs/call     calls    errors syscall
------ ----------- ----------- --------- --------- ----------------
 93.90    0.024588           1     39812         6 lseek
  3.10    0.000813           6       134         2 openat
  1.74    0.000456           3       156           read
  1.26    0.000329           2       135           close
------ ----------- ----------- --------- --------- ----------------
100.00    0.026186                  40237         8 total
```

9914 次尝试对应 40237 次系统调用，差不多每次尝试 4 次 `lseek`、零星几个 `read`。`lseek` 占绝大多数很好解释：`extractall` 每处理一个成员都要在 zip 文件里重新定位到该成员的压缩数据起点，读一段、发现解密失败、再退回来。整个进程在这四类系统调用上只花了 0.026 秒，剩余时间都在用户态做解密和 CRC 校验——瓶颈不在内核，而在 Python 层的重复劳动。

![strace 统计出的系统调用分布](图片/06-strace系统调用统计.png)

## 八、少写盘，快一半

既然瓶颈是用户态，就把每次尝试里最贵的两件事去掉：建目录、把解压结果写进磁盘。判断密码对不对其实不需要真的落盘，只要能解密并通过 CRC 校验就够了，`ZipFile.read()` 做的正是这件事。

```python
with zipfile.ZipFile(args.zfile) as zf:
    info = min(zf.infolist(), key=lambda i: i.file_size)
    name = info.filename
    ...
    try:
        zf.read(name, pwd=pwd.encode('utf-8'))
    except Exception:
        continue
```

只有命中之后才真正 `extractall` 一次。同一份字典、同一个目标：

```text
[+] success, password: 9913
[+] total attempts: 9914
python3 decode_fast.py ...  0.48s user  0.02s system  78% cpu  0.630 total
```

0.992 秒降到 0.630 秒，约 1.57 倍；按次数折算是从 9994 次/秒涨到 15736 次/秒。改动的只是"判断"和"写盘"拆开，逻辑一行没变。

![只做内存校验的版本把时间降到 0.630 秒](图片/08-内存校验版提速.png)

```mermaid
flowchart TD
    A[从字典读一行] --> B[去掉行尾换行符]
    B --> C[用该密码解密并校验]
    C --> D{密码正确?}
    D -- 否 --> E{字典读完?}
    E -- 没有 --> A
    E -- 读完 --> F[报告未命中]
    D -- 是 --> G[打印密码与尝试次数]
    G --> H[真正解压到目标目录]
```

## 九、密码空间有多大

用实测的 1 万次/秒（`extractall` 版）和 1.57 万次/秒（内存校验版）外推，最坏情况（密码排在字典最后）的耗时：

| 候选集 | 规模 | extractall 版 | 内存校验版 |
|---|---|---|---|
| 4 位数字 | 10,000 | 1.0 秒 | 0.6 秒 |
| 6 位数字 | 1,000,000 | 1.7 分钟 | 63.5 秒 |
| 8 位数字 | 100,000,000 | 2.8 小时 | 1.8 小时 |
| 6 位小写字母 | 308,915,776 | 8.6 小时 | 5.5 小时 |
| 8 位小写字母 | 208,827,064,576 | 242 天 | 154 天 |
| 8 位大小写+数字 | 218,340,105,584,896 | 693 年 | 440 年 |

这张表说明的是两件事。一是"位数"比"复杂度"更值钱：6 位数字只要 1.7 分钟，而 8 位小写字母就要 242 天，长度每上一个台阶，代价是几十倍地涨。二是真实攻击里很少真的穷举到底，靠的是字典——像 `123456`、`1314520` 这种带含义的组合，在字典里排得很靠前。

另外要注意，这里快到"每秒一万次"有个前提：`zipfile` 只能处理传统 ZipCrypto 加密。它的校验很弱，密码错的时候程序只要读 12 字节的加密头就能判定，所以单次尝试极便宜；这也正是"已知明文攻击"能成立的原因——拿到 12 字节已知明文就可以反推密钥流。换成 AES-256 加密的 7z 或 AES zip，每次尝试要先做一遍密钥派生，速率会掉好几个数量级，同样的字典就不再是几秒钟的事。

## 十、收尾

这次实验从头到尾只用了两个标准库：`zipfile` 负责解密和校验，`argparse` 负责把参数接进来。真正让它变成一个"工具"的，是那个不断换密码重试的循环，以及"密码错了怎么办"这个异常分支。

把三件事连起来看会清楚一些：

- 用户态看到的是"试一个密码"，内核看到的是每次尝试的一组 `lseek`/`read`/`close`；
- 单次尝试的成本决定了密码空间值多少钱，而这个成本取决于加密算法和实现方式，不取决于攻击者有多聪明；
- 所以防御的重点不在"藏"，而在"把每次尝试变贵"：口令够长够随机、让字典命中不了，或者干脆别用 zip 自带的弱加密。

改动的方向也留了几个没做完的：4 核机器上按密码分段开多进程、把 zip 一次性读进内存避免重复 `lseek`、按命中概率给字典排序。这些都属于"同一套逻辑，换更省的做法"，和第八节把落盘拆掉是一回事。

## 参考与版权说明

- 蓝桥云课《Python 实现 ZIP 暴力破解》，课程地址：https://www.lanqiao.cn/courses/636
- 课程第五节列出的参考书：《Python 绝技——运用 Python 成为顶级黑客》《Python 黑帽子——黑客与渗透测试编程之道》
- Python 3.5 标准库文档：`zipfile`、`argparse`
- Info-ZIP 3.0（`zip -P` 的加密方式为传统 ZipCrypto）
- Linux 5.15.0-164-generic，`strace` 系统调用统计

叶丁再（学号：20262809）。原创作品转载请注明出处：《Linux 内核分析》MOOC 课程：[http://mooc.study.163.com/course/USTC-100002900](http://mooc.study.163.com/course/USTC-100002900)。
