# 证据格式

--evidence 接受 UTF-8 JSON 列表，每项包含 name、status，以及可选 source。

~~~json
[
  {
    "name": "测试环境启动",
    "status": "unverified",
    "source": "等待接手者验证"
  }
]
~~~

status 仅支持 passed、failed、unverified。source 是来源说明，不会被当作命令执行，也不会读取其引用的任意文件。

passed 仅表示提供者声明该项通过，HTML 会明确显示 user-supplied。独立执行结果应在实际任务中记录，不把这个输入结构误认为经过验证的证据。

报告会保存证据的 name 和 source，因此不要把密钥、生产数据库连接字符串或私人日志贴入这些字段。完整日志可以留在用户授权的本地位置，以简短来源说明引用。

