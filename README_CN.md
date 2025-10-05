# LuaMC: Lua 5.1 字节码到 Minecraft 函数的翻译器

![WIP](https://img.shields.io/badge/status-work_in_progress-yellow.svg)
![Lua Version](https://img.shields.io/badge/Lua-5.1-blue.svg)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[English](README.md) | 简体中文

**LuaMC 是一个创新的工具，它将 Lua 5.1 脚本的强大功能带入 Minecraft 的数据包世界，让您在方块之间执行复杂的逻辑。**

通过将编译后的 Lua 5.1 字节码（`.luac` 文件）翻译成一系列的 Minecraft 函数，LuaMC 开启了游戏内编程的全新可能性——从复杂的自动化系统到自定义的游戏机制和互动体验，一切皆有可能。

---

## 🚀 项目亮点

*   **强大的脚本能力:** 在 Minecraft 中直接运行 Lua 5.1 脚本，利用其强大的逻辑处理能力。
*   **虚拟化执行:** 将 Minecraft 的命令系统巧妙地用作一个虚拟机，逐条解释并执行 Lua 字节码。
*   **高度的可扩展性:** 项目旨在提供一个健壮且可扩展的框架，忠实地将 Lua 的语义映射到 Minecraft 环境中。
*   **服务于社区:** 为广大 Lua 和 Minecraft 爱好者提供一个探索游戏编程边界的强大工具。

> **重要提示:** 本项目目前仅支持由官方 `luac` 编译器为 Lua 5.1 生成的字节码。

---

## 🚧 开发状态 (Work In Progress)

请注意，LuaMC 目前正处于开发阶段。虽然许多核心功能已经实现并可以正常工作，但仍有部分特性尚在完善中，并且一些不常用的 Lua 5.1 字节码指令还未被支持。

我们非常欢迎社区的贡献和反馈！如果您有任何想法或建议，请不要犹豫，随时提出。

---

## 📖 如何使用

按照以下步骤，即可在您的 Minecraft 世界中运行 Lua 脚本：

### 1. 编译您的 Lua 5.1 脚本

使用 `luac` 编译器（**必须是 Lua 5.1 版本**）将您的 `.lua` 脚本编译为字节码文件。

```bash
# 使用默认的 luac (需确保是 5.1 版本)
luac -o your_script.luac your_script.lua

# 或者显式调用 luac5.1
luac5.1 -o your_script.luac your_script.lua
```

### 2. 将字节码翻译为数据包

运行 `main.py` 脚本，将编译好的 `.luac` 文件转换为 Minecraft 数据包。

```bash
python main.py your_script.luac -o my_lua_datapack
```

这将在当前目录下生成一个名为 `my_lua_datapack` 的数据包文件夹。

### 3. 在 Minecraft 中安装数据包

将生成的 `my_lua_datapack` 文件夹复制到您的 Minecraft 世界存档的 `datapacks` 目录中。

### 4. 在游戏中执行 Lua 代码

进入您的世界，并按照以下顺序执行命令来管理和运行您的 Lua 代码：

*   **① 初始化虚拟机 (仅需一次):**
    在首次加载数据包或执行 `/reload` 后，运行此命令来设置所有必需的内部变量。
    ```mcfunction
    /function luamc:vm/internal/reset
    ```

*   **② 执行 Lua "Tick":**
    为了推进 Lua 虚拟机的执行，您可以选择单步执行或批量执行。
    ```mcfunction
    # 执行一个 Lua "Tick" (通常对应一小部分指令)
    /function luamc:tick

    # 为了更快的速度，一次性执行 1000 个 Lua "Tick"
    /function luamc:tick1k
    ```
    您需要重复执行 tick 函数，直到您的脚本执行完毕。

### 示例: "Hello, Minecraft!"

假设您有一个 `hello.lua` 脚本：

```lua
-- hello.lua
print("Hello from Lua in Minecraft!")
```

1.  **编译:** `luac -o hello.luac hello.lua`
2.  **翻译:** `python main.py hello.luac -o hello_world_datapack`
3.  **在 Minecraft 中:**
    *   安装 `hello_world_datapack` 数据包并进入游戏。
    *   首先运行 `/function luamc:vm/internal/reset`。
    *   然后，重复运行 `/function luamc:tick` 或 `/function luamc:tick1k`。
    *   您将会在游戏的聊天框或服务器后台看到 "Hello from Lua in Minecraft!" 的输出。

---

## ⚙️ 已支持的 Lua 5.1 字节码指令

<details>
<summary>点击展开/折叠已实现的指令列表</summary>

*   `MOVE`: 在寄存器之间移动值。
*   `LOADK`: 将常量加载到寄存器中。
*   `LOADBOOL`: 加载布尔值，并可选择性地执行跳转。
*   `LOADNIL`: 将 `nil` 加载到一系列寄存器中。
*   `GETGLOBAL`: 获取全局变量的值。
*   `GETTABLE`: 获取表（table）元素的值。
*   `SETGLOBAL`: 设置全局变量的值。
*   `SETTABLE`: 设置表元素的值。
*   `NEWTABLE`: 创建一个新表。
*   `SELF`: 为方法调用做准备。
*   `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `POW`: 数学运算。
*   `UNM`: 一元负运算。
*   `NOT`: 逻辑非运算。
*   `LEN`: 获取长度。
*   `CONCAT`: 字符串连接。
*   `JMP`: 无条件跳转。
*   `EQ`, `LT`, `LE`: 比较运算。
*   `TEST`: 条件测试并跳转。
*   `TESTSET`: 条件测试并赋值。
*   `CALL`: 函数调用。
*   `RETURN`: 从函数返回。
*   `FORLOOP`, `FORPREP`: 数字 `for` 循环。
*   `CLOSURE`: 创建闭包。
*   `SETLIST`: 设置表中的列表部分。

</details>

---

## ❌ 尚未支持的指令

以下指令由于其复杂性或当前 Minecraft 数据包架构的限制，暂未实现：

*   `GETUPVAL`: 获取 upvalue。
*   `SETUPVAL`: 设置 upvalue。
*   `TAILCALL`: 尾调用优化。
*   `CLOSE`: 关闭 upvalue。
*   `VARARG`: 处理可变参数。
*   `TFORLOOP`: 泛型 `for` 循环。

---

## 🤝 如何贡献

我们欢迎任何形式的贡献！无论是提交 Issue、修复 Bug 还是实现新的功能，都对项目有巨大的帮助。

1.  **Fork** 本仓库。
2.  创建一个新的分支 (`git checkout -b feature/AmazingFeature`)。
3.  提交您的更改 (`git commit -m 'Add some AmazingFeature'`)。
4.  推送到您的分支 (`git push origin feature/AmazingFeature`)。
5.  创建一个 **Pull Request**。

---

## 📄 许可证

本项目采用 **MIT 许可证**。详情请参阅 [LICENSE](LICENSE) 文件。
