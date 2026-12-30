# lovepaper-skill

一个 Claude Code skill：把两个人的聊天记录做成一篇能打印、能送人的年度论文 PDF。

## 安装

所有项目都能用：

```
git clone https://github.com/Lin-A1/lovepaper-skill.git ~/.claude/skills/lovepaper
pip install pymupdf jieba
```

Windows PowerShell 里把路径换成 `$HOME\.claude\skills\lovepaper`。只给一个项目用，就克隆到那个项目的 `.claude/skills/lovepaper`。还需要 Chrome、Chromium 或 Edge 任意一个。

## 使用

新开一个对话，输入 `/lovepaper`，或者直接说「帮我把和某某的聊天记录做成 LovePaper」。

没有数据也可以先看效果：`python scripts/sample_chat.py 试跑/` 会造一份假的聊天记录。

## 注意

- 不包含任何真实的聊天内容，测试数据都是随机生成的。
- 不包含导出聊天记录的脚本，做法见 `references/data.md`。
- 聊天数据不要放进这个文件夹，也不要提交上来。

名字和最初的想法来自 [LovePaper-Web](https://github.com/javanaa/LovePaper-Web)。
