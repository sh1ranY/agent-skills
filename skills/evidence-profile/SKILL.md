---
name: evidence-profile
description: "Compare a portfolio, status update or personal claim with supplied evidence and propose accurate wording. 用于个人项目复盘、简历证据核对与事实校准。"
---

# Evidence profile

Choose the version that actually produced the result. A newer draft may change the explanation without changing the measured build. For each important claim, keep the source, the person’s contribution, the observable result and the most important limitation.

| Evidence available | Wording it can support | Still unknown |
| --- | --- | --- |
| Design or implementation | Proposed, designed or implemented | Whether it ran |
| Logs from a simulator or replay | Passed in the stated simulation, with denominator | Behaviour on the physical device |
| Recorded bench trial | Observed under the documented setup | Field reliability |
| Submission receipt | Submitted | Acceptance and publication |
| Authenticated view | Visible to that account | Anonymous access |

Keep team outcomes distinct from individual contributions. Mark inference as inference. Use the least revealing source that supports a public sentence. Credentials, original correspondence and raw private material stay outside the output.

Example. A fictional controller keeps a target in 8 of 10 recorded replays. A single desk demonstration shows the actuator moving. A supportable line is “Implemented a tracking controller and maintained lock in 8 of 10 software replays. Demonstrated actuator motion on a desk prototype.” The bench demonstration does not measure tracking accuracy.

中文示例：把“实测成功率 80%”改成“十段软件回放中有八段保持跟踪，另做过一次桌面动作演示”。只有当前证据能支持的内容才进入公开表述。
