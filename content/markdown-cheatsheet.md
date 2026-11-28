---
title: Obsidian Markdown 语法速查表
date: 2026-10-07 23:00:00
tags:
  - Markdown
  - Obsidian
  - 备忘
  - 写作工具
---

> 适用于 Obsidian 与 Quartz 站点写作，Obsidian 阅读视图可直接预览。

## 一、标题

# 一级标题
## 二级标题
### 三级标题
#### 四级标题
##### 五级标题
###### 六级标题

## 二、文本样式

**粗体文本**

*斜体文本*

***粗斜体文本***

~~删除线~~

`行内代码`

==高亮文本==（Obsidian 原生支持）

上标：x^2^ + y^2^ = z^2^

下标：H~2~O

## 三、段落与换行

这是第一段。

这是第二段。（空一行 = 新段落）

这是第一行。  
这是第二行。（行尾两个空格 = 换行）

## 四、列表

### 无序列表

- 项目一
- 项目二
  - 子项目 A
  - 子项目 B
- 项目三

### 有序列表

1. 第一步
2. 第二步
   1. 子步骤 a
   2. 子步骤 b
3. 第三步

### 任务列表

- [x] 已完成任务
- [ ] 未完成任务
- [ ] 另一个待办

## 五、引用与 Callout

> 这是一段引用文本。
> 可以跨多行。

> [!note] 提示
> Obsidian 支持 callout，Quartz 同样能渲染。

> [!warning]- 可折叠的警告
> 点击标题可展开/折叠。

## 六、代码块

### 行内代码

使用 `npx quartz build` 构建站点。

### 围栏代码块

```python
def greet(name):
    print(f"Hello, {name}!")

greet("World")
```

```bash
npx quartz build --serve
```

## 七、链接

### 外部链接

[GitHub](https://github.com "鼠标悬停提示")

[Obsidian 官网](https://obsidian.md)

### 内部双链（Obsidian 核心语法）

[[index|首页]]

[[PID自整定]]

[[PID自整定|自定义显示文字]]

### 引用式链接

[Google][1] 和 [Bing][2]

[1]: https://www.google.com
[2]: https://www.bing.com

## 八、图片与嵌入

### 标准 Markdown 图片

![替代文本](https://example.com/photo.jpg)

### Obsidian 嵌入（推荐）

语法示例（实际使用时换成你自己的图片文件名）：

```
![[你的图片.png]]
![[你的图片.png|300]]
![[你的图片.png|替代文字 300]]
```

### 嵌入整篇笔记

```
![[另一篇笔记]]
```

## 九、表格

| 姓名 | 年龄 | 城市 |
|------|------|------|
| 张三 | 25   | 北京 |
| 李四 | 30   | 上海 |

| 左对齐 | 居中对齐 | 右对齐 |
|:-------|:--------:|-------:|
| 文本   | 文本     | 文本   |
| 内容   | 内容     | 内容   |

## 十、分割线

---

## 十一、标签

正文中直接写标签，Obsidian 和 Quartz 都会生成标签页：

#Obsidian #Markdown #写作工具

也可以在 frontmatter 的 `tags` 字段中声明。

## 十二、数学公式

Obsidian 与 Quartz 均原生支持 KaTeX，无需插件。

行内：$E = mc^2$

块级：

$$
\sum_{i=1}^{n} x_i = x_1 + x_2 + \cdots + x_n
$$

## 十三、Mermaid 图

```mermaid
graph TD
  A[写笔记] --> B{本地预览}
  B -->|满意| C[同步到 Quartz]
  B -->|不满意| A
  C --> D[构建并部署]
  D --> E[线上更新]
```

## 十四、脚注

这是一个带脚注的句子。[^1]

[^1]: 这是脚注内容，会显示在页面底部。

## 十五、Frontmatter 字段（Obsidian / Quartz 通用）

```yaml
---
title: 文章标题
date: 2026-10-07 22:30:00
tags:
  - Obsidian
  - Markdown
aliases:
  - 速查表
description: 页面摘要，用于搜索和分享预览
---
```

Quartz 会忽略不认识的字段，但建议只保留上述通用字段。

## 附：常用命令

```bash
# 同步知识库到 Quartz 并重建
python sync_from_vault.py
npx quartz build

# 本地预览
python preview.py 8080
```

> 提示：Obsidian 的 `[[双链]]`、`![[嵌入]]`、callout、`==高亮==` 是原生语法，在 Quartz 中同样可用；Hexo 的 `{% asset_img %}` 等标签插件语法在两者中都不支持。
