# 软件交付验收助手 · Repo Handoff

交付前最怕的不是缺一份文档，而是把“应该能用”写成了“已经验收”。这个 Skill 将文件事实、提供的证据与未验证事项分开记录。

Evidence-based project handoff with a file inventory, SHA256 manifest and explicit unverified checks.

**MIT 免费开放源码。欢迎 [关注作者 nabuna936-web](https://github.com/nabuna936-web)，也欢迎给本仓库 Star，帮助更多人找到它。关注完全自愿，使用无需关注或付款。**

需要把这个 Skill 接入自己的业务，或定制 Skill、报告和工作流？查看 [定制服务](SERVICES.md)，通过 [服务咨询表单](https://github.com/nabuna936-web/repo-handoff-skill/issues/new?template=service.yml) 联系作者。

![示例报告预览，数据全部为合成示例](docs/preview.svg)

[分步结果示意 GIF](docs/demo.gif) · [MP4 演示](docs/demo.mp4)

[下载 Skill](https://github.com/nabuna936-web/repo-handoff-skill/releases/latest) · [Skill 指令](SKILL.md) · [使用说明](#快速开始) · [隐私](PRIVACY.md)

## 能做什么

- 只读扫描项目，编目文件并生成 SHA256 校验清单。
- 检测有限凭据线索，仅显示位置，隐藏匹配值。
- 生成可搜索、打印的 HTML 报告和 Markdown 接手清单。
- 测试始终明确是否实际执行，用户提供的证据单独标记。

## 快速开始

需要 Python 3.11+，运行脚本仅使用标准库，无须 pip 安装。Windows 可以把下方的 python 改为 py -3.11，macOS/Linux 可用 python3。

下载 Releases 中的 ZIP，解压后进入项目目录，将 Skill 安装到本机 Codex。

~~~text
python scripts/install_skill.py
~~~

若已安装同名目录，脚本会停止，先比较本地改动再更新。支持 --skills-dir 指定其他技能目录。安装源目录名带 -main 也不影响安装后的 Skill 名称。

在 Codex 里直接说下面这句话。

~~~text
使用 $repo-handoff-skill，为这个项目整理交付验收材料，列出已验证和未验证事项，生成本地报告。
~~~

也可以直接运行命令生成示例报告。

~~~text
python scripts/handoff.py examples/project --output outputs/demo
~~~

打开新生成目录中的 index.html，可搜索结果，并用浏览器打印为 PDF。示例命令只用合成数据。再次运行时请更换输出目录，避免覆盖已有报告。

## 演示和测试

examples 目录包含合成输入，docs/demo 包含实际运行脚本生成的示例报告。下载报告后用浏览器打开 index.html，GitHub 文件页不会直接执行 HTML。

~~~text
python -m unittest discover -s tests -v
~~~

首版包含 3 项核心测试，覆盖具体边界，详见 tests。测试在本地执行，不代表已在所有平台或真实客户场景验证。

## 使用边界

不运行项目命令，不打包源代码，不证明项目测试通过或安全。默认跳过常见私人配置与依赖目录；扫描有边界，仍需人工审核。

报告和数据默认留在本地。不要把私人报告加入公开仓库。三个新 Skill 来自热门用途调研，目前没有热门排名或市场验证。[选题来源](references/research.md)列出调研日期和来源，代码与文档为本次原创。

## 定制与授权

MIT 许可允许免费和商业使用，见 [LICENSE](LICENSE)。开源版已提供上面列出的功能，其他需求需另行评估，提交咨询不产生订单。

- [关注作者](https://github.com/nabuna936-web)
- [定制 Skill / 业务流程适配](SERVICES.md)
- [报告问题](https://github.com/nabuna936-web/repo-handoff-skill/issues)

如果发现问题，优先提供合成输入和复现步骤，不要公开密钥、真实客户资料或完整私人日志。

