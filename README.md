<p align="center">
  <a href="examples/demo.pdf"><img src="docs/hero.webp" alt="LovePaper 示例：一篇由聊天记录写成的论文" width="100%"></a>
</p>

<p align="center">
  <b>一个给 AI agent 用的 skill：把两个人的聊天记录，做成能打印、能送人的年度论文。</b>
</p>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-b8456f?style=flat-square" alt="MIT"></a>
  <a href="https://agentskills.io"><img src="https://img.shields.io/badge/format-Agent%20Skills-df7196?style=flat-square" alt="Agent Skills"></a>
  <img src="https://img.shields.io/badge/python-3.9%2B-7a5bb5?style=flat-square" alt="Python 3.9+">
</p>

<p align="center">
  <a href="examples/demo.pdf"><b>看完整示例</b></a> ·
  <a href="#安装">安装</a> ·
  <a href="#使用">使用</a> ·
  <a href="#隐私">隐私</a>
</p>

---

## 预览

> 示例里的小满和阿树是虚构的，每一条消息都是随机生成的。

<table>
  <tr>
    <td width="50%" align="center"><img src="docs/time.webp" alt="钟点折线和星期热力图"><br><b>什么时候在说话</b><br>从深夜搬到了傍晚</td>
    <td width="50%" align="center"><img src="docs/calendar.webp" alt="三年的聊天日历"><br><b>每一天</b><br>三年铺在一张日历上</td>
  </tr>
  <tr>
    <td width="50%" align="center"><img src="docs/words.webp" alt="口头禅和每月的词"><br><b>怎么说话</b><br>谁的口头禅，哪个月的词</td>
    <td width="50%" align="center"><img src="docs/honest.webp" alt="讨论和结论"><br><b>哪些结论靠得住</b><br>一个月的热闹，不写成一整年</td>
  </tr>
</table>

## 它会做什么

- **数全**：谁先开口、谁说最后一句、几点最热闹、各自的口头禅、谁向谁学了哪个词，逐年逐月都算。
- **读过再写**：你同意之后，AI 会读一部分原文，写一节「我读到的两个人」。不同意也能做，就像示例这样，只用统计。
- **写成真的论文**：标题取自你们自己的话，有摘要、定义、编号图表、讨论、局限和参考文献。
- **交付前检查**：旧版的数字有没有漏，引用的原话对不对得上，有没有混进手机号、证件号和不想出现的词。

## 安装

**1. 装依赖**，另外需要 Chrome、Chromium 或 Edge 任意一个：

```
pip install pymupdf jieba
```

**2. 把 skill 放到你的 agent 会读的位置**：

```
# Claude Code
git clone https://github.com/Lin-A1/lovepaper-skill.git ~/.claude/skills/lovepaper

# Codex / Cursor / Gemini CLI / GitHub Copilot / OpenCode / Kimi Code
git clone https://github.com/Lin-A1/lovepaper-skill.git ~/.agents/skills/lovepaper
```

Windows PowerShell 里把 `~` 换成 `$HOME`。

<details>
<summary>只给一个项目用，或者你的 agent 不支持 skill</summary>

<br>

- **只给一个项目用**：克隆到项目里的 `.claude/skills/lovepaper`（Claude Code）或 `.agents/skills/lovepaper`（其他）。
- **看到两个同名的 skill**：Cursor、GitHub Copilot 和 OpenCode 两个位置都会读，留一份就好。
- **不支持 skill 的 agent**：克隆到任意位置，对它说「读 lovepaper-skill 里的 SKILL.md，按里面的步骤帮我做一份 LovePaper」。它要能读写文件、运行命令。

</details>

## 使用

新开一个对话，直接说：

> 用 lovepaper，帮我把和某某的聊天记录做成今年的论文。

它会先问你送给谁、名字怎么印、能不能读原文，再开始做。在 Claude Code 里也可以输入 `/lovepaper`。

聊天记录要先导出，格式和做法见 [`references/data.md`](references/data.md)。想先看效果，可以用假数据跑一遍，在这个文件夹里运行：

```
python scripts/sample_chat.py 试跑
python scripts/stats.py --chat 试跑/聊天.json --voices 试跑/语音.json --year 2026 --out 试跑/stats.json --names "小满,阿树"
python examples/demo_paper.py scripts 试跑/stats.json 试跑/论文.html
python scripts/render.py 试跑/论文.html 试跑/论文.pdf
```

## 隐私

- **统计在你自己的电脑上完成。** AI 看到的是统计结果。
- **读原文之前会先问你。** 读到的内容会经过你所用模型的服务商处理。
- **送出去之前，先告诉对方**有 AI 统计过或读过你们的聊天。聊天记录是两个人的。
- **不要把聊天数据提交到这个仓库。** 仓库里没有任何真实聊天，也不包含导出聊天记录的脚本。

## 许可证

[MIT](LICENSE)。名字和最初的想法来自 [LovePaper-Web](https://github.com/javanaa/LovePaper-Web)。
