<p align="center">
  <a href="examples/demo.pdf"><img src="docs/hero.webp" alt="你们的聊天记录，登上期刊封面了。一朵由 11,129 条消息开成的花" width="100%"></a>
</p>

<p align="center">
  <a href="examples/demo.pdf"><b>读一篇完整的示例</b></a>　·　<a href="#拿到你们的那一期"><b>开始做</b></a>　·　<a href="#隐私"><b>隐私</b></a>
</p>

<p align="center">
  <sub>一个 AI agent skill，支持 Claude Code · Codex · Cursor · Gemini CLI · GitHub Copilot · OpenCode · Kimi Code</sub>
</p>

<br>

<h2 align="center">每段关系，都是一期封面</h2>

<table>
  <tr>
    <td width="25%"><a href="docs/flower.webp"><img src="docs/flower.webp" alt="花：恋人的一年"></a></td>
    <td width="25%"><a href="docs/trail.webp"><img src="docs/trail.webp" alt="星轨：有时差的一年"></a></td>
    <td width="25%"><a href="docs/mountain.webp"><img src="docs/mountain.webp" alt="群山：和妈妈的一年"></a></td>
    <td width="25%"><a href="docs/vinyl.webp"><img src="docs/vinyl.webp" alt="唱片：和老朋友的一年"></a></td>
  </tr>
  <tr>
    <td align="center"><b>花</b><br><sub>一次聊天，开出一根花蕊<br>颜色是当时的天色</sub></td>
    <td align="center"><b>星轨</b><br><sub>一次聊天，划过一道弧<br>一圈是二十四小时</sub></td>
    <td align="center"><b>群山</b><br><sub>一个月，叠起一重山<br>山峰是话最多的那几天</sub></td>
    <td align="center"><b>唱片</b><br><sub>一整年，刻成一圈圈沟槽<br>聊得越多，纹路越亮</sub></td>
  </tr>
</table>

<p align="center">
  不是套模板。花蕊多长、山有多高、太阳停在哪里，<br>
  都由你们什么时候说话、说了多少来决定。<b>没有两段关系会画出同一张封面。</b>
</p>

<br>

<h2 align="center">翻开，是一篇真的论文</h2>

<p align="center">
  <a href="examples/demo.pdf"><img src="docs/open.webp" alt="封面和摊开的论文内页" width="100%"></a>
</p>

<p align="center">有摘要、有图表、有参考文献，还会老老实实写上「本文的局限」。它会告诉你们这样的事：</p>

> **「到家没」886 次，「在路上」893 次，三年里从来没有反过来过。**
>
> **话从深夜，挪到了傍晚六点。**
>
> **2026 年看起来聊得更多。去掉十一月，其实更少。**

<p align="center"><sub>示例里的人都是虚构的，每一条消息都是随机生成的。</sub></p>

<br>

## 拿到你们的那一期

**1. 安装**

```
pip install pymupdf jieba

# Claude Code
git clone https://github.com/Lin-A1/lovepaper-skill.git ~/.claude/skills/lovepaper

# Codex / Cursor / Gemini CLI / GitHub Copilot / OpenCode / Kimi Code
git clone https://github.com/Lin-A1/lovepaper-skill.git ~/.agents/skills/lovepaper
```

还需要 Chrome、Chromium 或 Edge 任意一个。Windows PowerShell 里把 `~` 换成 `$HOME`。

**2. 新开一个对话，说一句**

> 用 lovepaper，把我和某某今年的聊天记录做成一期。

它会先问你送给谁、名字怎么印、能不能读原文，再动手。聊天记录怎么导出，见 [`references/data.md`](references/data.md)。

**3. 打印出来，送给 TA**

<br>

<details>
<summary><b>没有数据，先玩一下</b></summary>

<br>

用虚构的聊天跑一遍，在这个文件夹里运行：

```
python scripts/sample_chat.py 试跑 --who 时差
python scripts/cover.py --chat 试跑/聊天.json --year 2026 --names "南星,十七" --style 星轨 --title "你那边几点" --out 试跑/封面.png
```

`--who` 可以换成 `恋人`、`时差`、`妈妈`、`老友`，`--style` 可以换成 `花`、`星轨`、`群山`、`唱片`。

</details>

<details>
<summary><b>论文里会写什么</b></summary>

<br>

- **谁先开口，谁说最后一句**，几点最热闹，哪个月话最多，逐年逐月都算。
- **各自的口头禅**，谁向谁学了哪个词，哪些词三年都没有混过。
- **我读到的两个人**：你同意之后，AI 会读一部分原文，写下计数看不出来的事。不同意也能做，示例就是只用统计写的。
- **第一作者是谁**：哪个 AI 写的，就署哪个。文中的错误也由它负责。
- **交付前检查**：引用的原话对不对得上，旧版的数字有没有漏，有没有混进手机号、证件号和不想出现的词。

</details>

<details>
<summary><b>只给一个项目用，或者你的 agent 不支持 skill</b></summary>

<br>

- **只给一个项目用**：克隆到项目里的 `.claude/skills/lovepaper`（Claude Code）或 `.agents/skills/lovepaper`（其他）。
- **看到两个同名的 skill**：Cursor、GitHub Copilot 和 OpenCode 两个位置都会读，留一份就好。
- **不支持 skill 的 agent**：克隆到任意位置，对它说「读 lovepaper-skill 里的 SKILL.md，按里面的步骤帮我做一期」。它要能读写文件、运行命令。

</details>

## 隐私

聊天记录是两个人的。

- **统计和封面都在你自己的电脑上完成。** AI 看到的是统计结果。
- **读原文之前会先问你。** 读到的内容会经过你所用模型的服务商处理。
- **送出去之前，先告诉对方**有 AI 统计过或读过你们的聊天。
- **不要把聊天数据提交到这个仓库。** 这里没有任何真实聊天，也不包含导出聊天记录的脚本。

<br>

<p align="center">
  <sub><a href="LICENSE">MIT</a>　·　名字和最初的想法来自 <a href="https://github.com/javanaa/LovePaper-Web">LovePaper-Web</a>　·　刊名字体 Bodoni Moda（OFL）</sub>
</p>
