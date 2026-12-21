# counter-scout

一句话说症状，告诉你该看哪些 counter / KPI。
Describe a symptom in one sentence; get the counters that describe it.

## 为什么 / Why

一台网络设备有成千上万个 counter。出问题时，第一步往往不是"怎么修"，
而是"我该看哪个 counter"。这一步今天靠经验和翻文档，counter-scout 把它变成一次搜索。

## 用法 / Usage

```bash
python counter_scout.py "话务量是否正常" --top 5
python counter_scout.py "掉话" --top 5
python counter_scout.py --csv my_counters.csv "CPU 高"
```

输出按相关度排序的 counter 名单 + 中文说明。

## 数据 / Data

- 默认自带合成样例字典 `data/sample_counters.csv`（**不含任何真实网络数据**）
- 自有字典格式：CSV，列 = `name,category,description,description_en`
- 只索引"字典"（名字 + 描述，通常几 MB），**不碰远程服务器上的测量数据**

## 原理（v0）/ How (v0)

- 纯 Python 标准库，零依赖
- 双语同义词扩展：话务→traffic/prb/erlang，掉话→drop/release，……
- 计分 = counter 名命中 ×2 + 描述命中 ×1 + 模糊匹配加分

## 路线图 / Roadmap

- [ ] 本地 embedding 语义搜索（离线，不依赖公司 API）
- [ ] 厂商字典包（社区贡献，脱敏）
- [ ] 远程字典只读连接器（只读名字和描述）

## 安全 / Safety

真实 counter 字典属于你和你的雇主，**不要提交到公开仓库**。
本仓库只放合成样例。
