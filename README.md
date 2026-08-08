# AI 研究协议

一套与具体模型无关的工作协议，用来把模糊问题转化为有证据支撑的判断、决策和可验证成果。

## 核心原则

1. 简单问题直接回答；复杂问题先理解用户真正想解决什么，拿不准时先简短确认，不自行脑补。
2. 明确区分事实、计算、推断、假设、偏好和未知项。
3. 复杂问题从第一性原理拆解。
4. 根据“答错的代价”决定证据强度。
5. 重要结论必须寻找反证、替代解释和失效条件。
6. 权限和信息足够时，直接把工作做到可用并完成验证；只有遇到真正需要用户决定的事项才提问。

## 目录说明

- [`protocol/`](protocol/)：与模型无关的核心规则。
- [`memory/`](memory/)：经过脱敏、可以长期复用的错误经验。
- [`evals/`](evals/)：回归测试案例和评分标准。
- [`adapters/`](adapters/)：ChatGPT、Claude、Codex、Qoder 的接入文件。
- [`templates/`](templates/)：可复制使用的决策记录模板。
- [`GOVERNANCE.md`](GOVERNANCE.md)：修改 Git 前必须讨论并获得明确确认的授权制度。
- [`authorizations/`](authorizations/)：经过脱敏的 Git 修改授权记录。

## 建议加载顺序

任何任务都先加载 `protocol/00-core.md`。复杂问题、决策型任务或执行型任务，再按需要加载其他协议模块。只加载当前平台对应的适配文件，不要把所有内容一次性塞进上下文。

## 各平台怎么用

- ChatGPT：把 `adapters/chatgpt/custom-instructions.md` 复制到“自定义指令”或项目指令。
- Claude：把 `adapters/claude/CLAUDE.md` 放在项目根目录。
- Codex：安装或链接 `adapters/codex/ai-research-protocol/` 这个 Skill。
- Qoder：把 `adapters/qoder/AGENTS.md` 放到项目根目录，或按其当前规则文件机制接入。

平台能力可能变化，所以适配文件应该保持精简；核心方法论始终以 `protocol/` 为准。

## 规则如何更新

模型在修改任何 Git 内容前，必须先与用户讨论修改理由、范围、风险、验证和回滚方式，并获得“可以提交”或同等清晰的明确确认。确认后模型可以一次完成修改、测试、提交、推送和合并，不要求用户再去 GitHub 审批。超出已确认范围时必须停止并重新确认。详细流程见 [`GOVERNANCE.md`](GOVERNANCE.md)。

## 隐私规则

不要提交密码、密钥、私人原始材料、完整私人对话或包含身份信息的错误日志。错误账本只记录脱敏后的通用经验。

## 许可

本项目采用 MIT License。
