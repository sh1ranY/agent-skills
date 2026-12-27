# Material Design 3

核对日期 2026-12-26 · [布局](https://m3.material.io/foundations/layout/layout-overview/overview) · [断点](https://m3.material.io/foundations/layout/breakpoints/overview) · [间距](https://m3.material.io/foundations/layout/grids-spacing/spacing)

## 栅格
按可用窗口决定大窗格，再分配窗格里的内容列。
一固定一弹性时，固定窗格默认 360dp。中宽屏密集数据优先单栏。

## 间距
Compact 页边 16dp，Expanded 页边 24dp，栏间距 24dp。
Medium 的页边数值，这份文档没讲，需单独记录项目选择。

## 断点
| 窗口宽度 dp | 建议窗格 |
|---|---|
| Compact <600 | 1 |
| Medium 600–839 | 1 优先，也可 2 |
| Expanded 840–1199 | 1 或 2，优先 2 |
| Large 1200–1599 | 1 或 2，优先 2 |
| Extra-large ≥1600 | 1 至 3 |

## 对齐
同类元素保持一致尺寸和间隔，页边与栏距限定共同起点。
重排时先确定需要保留的相邻关系。手机导航放在底部易触达处。

## 视觉层级
跨断点分别判断要显示什么、如何分栏、放大、移动或替换。
用显隐、浮起和重排保留首要任务，避免机械缩小整页。

## 留白
靠近表示相关，主内容周围多留空间。分隔线、边框和阴影可补充分组。
文字行长建议 40–60 个字符，宽屏可用更宽松的留白控制行长。
