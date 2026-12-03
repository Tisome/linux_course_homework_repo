# 健康记录助手

跟着《零基础 AI 编程实战课》做的一个真项目：记每天的身体数据，看得见走势。

教程原本用 OpenCode + DeepSeek，这个仓库是在 DeepSeek Harness（同样是 AI 编程智能体，模型同为 deepseek-flash）里做出来的，四次迭代对应教程的 1、2、4、10 章。

## 怎么跑

```bash
# 1) 起服务端（同时提供静态页面和 JSON 接口）
python server.py            # 默认 http://127.0.0.1:8123

# 2) 浏览器打开
#    http://127.0.0.1:8123

# 3) 跑检查
run-tests.cmd              # 等价于 python -m unittest discover -s tests -v

# 4) 看库里到底存了什么
python query_entries.py
```

只双击 `index.html` 也能用：拿不到接口时页面会退化成纯本地模式，数据只进 localStorage。

## 目录

```
AGENTS.md                  给接手项目的 AI 的规则（范围、术语、存储键）
docs/迭代-N-需求卡.md       每次迭代的需求与可勾选验收
index.html style.css app.js 前端（原生 JS，无框架无 CDN）
server.py                  Python 3 标准库 + SQLite 的接口与静态服务
query_entries.py           只读地看一眼库里的行
tests/test_server.py       11 条 unittest 检查
run-tests.cmd              一键跑检查（Windows）
shots/                     开发过程与运行结果截图
```

## 迭代记录

| 迭代 | 做了什么 | 状态 |
| --- | --- | --- |
| 1 | 记一条 / 看列表 / 删除，数据存浏览器 | 完成 |
| 2 | 补记昨天 + Python 服务端 + SQLite 同步 | 完成 |
| 4 | 最近 7 天体重折线 + 睡眠柱子（手写 SVG） | 完成 |
| 10 | 先写 11 条检查，改坏一次验证检查真的会红 | 完成 |

教程里剩下的迭代（PWA、多账号、微信小程序、读图录入、运动计划、发布与维护、复盘）没有做，理由写在实验报告第七节。

## 接口

| 方法 | 路径 | 说明 |
| --- | --- | --- |
| GET | `/api/entries` | 拉全量，返回 `{version, entries}` |
| POST | `/api/entries` | `{entries:[...]}` 按 `id` 幂等写入，返回写入后的全量 |
| DELETE | `/api/entries/<id>` | 删一条，返回剩下的全量 |
| GET | `/api/health` | 存活检查 |

## 已知问题

- 同步是全量拉 + 全量推，数据量一大就会变慢；教程里的"增量同步"没做。
- 冲突只按 `updatedAt` 字符串比较，两台机器时钟差太多会判错。
- 没有删除墓碑：A 设备删掉的记录，B 设备下次全量拉会真的消失，但如果 B 手里还有旧副本，再推一次会把它复活。
