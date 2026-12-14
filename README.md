# 招商接待与参观 SOP 交付包（SOP-RECEPTION-001）

覆盖「线索预约参观 → 前一天确认 → 到访登记 → 参观 → 需求访谈 → 24 小时内录入拜访纪要与下一步 → 48 小时内发送方案」的全流程 SOP。岗位逐字沿用订单原文：**前台、招商顾问**。全部岗位、站点、数值为虚构示意，不含真实人员、企业或客户名称。

## 交付物

| 文件 | 内容 |
|---|---|
| `docs/sop.md` | SOP 正文：流程总览 + 7 步细则（每步责任岗位/时限/必填输出/异常路径），24h/48h SLA 硬约束写明 |
| `data/steps.json` | 步骤机器可读版（JSON）：7 步 × step_id/name/responsible_role/deadline/sla_hours/reminder_offset_ratio/required_output/skip_condition |
| `data/steps.schema.json` | JSON Schema 2020-12（岗位枚举锁死「前台/招商顾问」；SLA 步骤锁 24/48 与 0.8 提醒偏移） |
| `docs/needs-interview-outline.md` | 需求访谈提纲：14 问（≥12），5 组展开，每问标注回填 CRM 字段或驱动的下一步决策，含 3 个资格淘汰探针 |
| `diagrams/tour-route.svg` / `.png` | 参观动线示意图：前台 → 开放工位 → 独立办公室 → 共享空间 → 洽谈室（站点逐字沿用订单原文），每站建议时长与讲解要点 |
| `diagrams/tour-route-rainy.svg` / `.png` | 雨备动线：站点间改走室内连廊（虚线），五站顺序与讲解内容不变 |
| `scripts/verify.py` / `make_diagram.py` | 五闸验证 + 图表重建管线 |
| `evidence/verify_output.txt` | 逐闸 pass/fail 真实运行日志 |

## 验证（verification）

```bash
python scripts/verify.py        # 五闸全过输出 VERIFY: PASS，任一失败 exit 1
python scripts/make_diagram.py  # 重建两张动线图（SVG + PNG）
```

| 闸 | 断言 |
|---|---|
| G1 | steps.json 通过 JSON Schema 2020-12 校验；≥7 步且步骤名与订单原文逐一对应；每步 responsible_role/deadline/required_output 非空 |
| G2 | step-06 sla_hours==24、step-07 sla_hours==48（AC3），SOP 正文同句写明；SLA 步骤 reminder_offset_ratio==0.8 |
| G3 | 访谈提纲 ≥12 问（实交 14 问），恰 3 个资格淘汰探针，每问标注回填字段或决策 |
| G4 | 两张动线图 SVG 均含订单五站逐字且顺序一致，PNG 渲染存在 |
| G5 | 岗位逐字：roles 恰为「前台/招商顾问」，交付文本不得出现同义改写词；虚构扫描（工单号/本机路径/电话/密钥形态）零命中 |

环境：Python 3.13（Windows）、jsonschema（schema 校验）、pypdfium2/Pillow（图表目检）、本机 Edge/Chrome headless（SVG→PNG 离线渲染，无第三方 SDK、无网络调用）。

## 集成点（兄弟工单接口桩）

- 访谈提纲中回填的 `crm_leads.*` 字段名引用 CRM 线索模型（兄弟工单），以其正式版本为准；
- `steps.json` 的 `sla_hours` / `reminder_offset_ratio` 供工作台任务分配与提醒逻辑直接消费（SLA 80% 时点触发提醒）。

## 虚构数据声明

所有岗位、企业、人名、数值均为虚构示意；示例不含真实电话、IP 与客户名称；验证闸 G5 对交付全文做术语逐字与虚构扫描，零命中为放行条件。
