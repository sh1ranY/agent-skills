# Apple HIG

核对日期 2026-12-26 · [布局](https://developer.apple.com/design/human-interface-guidelines/layout) · [可访问性](https://developer.apple.com/design/human-interface-guidelines/accessibility) · [排印](https://developer.apple.com/design/human-interface-guidelines/typography)

## 栅格
布局参考线定义可排内容的矩形区域，安全区用于避开系统遮挡。
Mac 与 iPhone 的通用固定列数，这份文档没讲。电视网格示例不移植到手机。

## 间距
用间隔让人分辨操作组，必要时辅以容器或分隔线。
iOS、iPadOS 默认点击框 44×44 pt，最小 28×28 pt。
macOS 默认 28×28 pt，最小 20×20 pt。点击框与图标尺寸分开决定。

## 断点
iOS 与 iPadOS 的横向和纵向各有 compact、regular 两类。
按窗口实际空间切换布局，检查多任务及旋转。统一网页像素阈值，这份文档没讲。

## 对齐
同层内容沿阅读起点对齐，缩进表达从属。
换语言、放大文字、改变窗口后，保持操作和内容之间的关系。

## 视觉层级
把重要内容放在阅读顺序前面，次要细节按需展开。状态不要只靠颜色。
iOS、iPadOS 默认文字 17 pt、下限 11 pt，macOS 为 13 和 10 pt。少用轻字重。
17 pt 及以下检查 4.5:1，18 pt 档可用 3:1。分别核验深浅背景。

## 留白
给文字放大、本地化和系统界面预留空间，避免控制层遮住关键内容。
检查窄窗中留白是否挤掉操作。网页 px 与原生 pt 的映射由项目确定。
