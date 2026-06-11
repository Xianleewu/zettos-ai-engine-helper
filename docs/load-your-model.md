# 加载自己的模型

本文讲怎么把**已经是引擎支持格式**的模型放上设备并加载。本文**不涉及**格式转换/量化
(那是另一个大话题)。

## 支持的格式(与设备架构相关)

| 架构 | 后端 | 模型格式 |
|------|------|----------|
| x86_64 | OpenVINO / OpenVINO-GenAI | OpenVINO IR(`.xml` + `.bin`) |
| aarch64 / RK | RKNN / RKLLM | `.rknn` / RKLLM 目录 |

把模型文件拷到设备上某个目录(下文用 `<MODEL_DIR>` 占位)。

## 两条加载路径

### 路径 A:运行时动态加载(`load_model` API)

最简单,不改配置文件:

```python
from zettos_ai import ZettosAIClient
client = ZettosAIClient()

loaded = client.management.load_model([
    {"model_type": "ocr", "model_path": "<MODEL_DIR>/your_ocr_model"},
])
print(loaded)   # [{"model_type":"ocr","instance_id":"..."}]

# 用返回的 instance_id 推理
print(client.ocr.recognize(loaded[0]["instance_id"], source_path="/dev/path/a.png"))
```

`load_model` 字段:`model_type`(必填)、`model_path`(可选,省略时按 config 默认查找)、
`backend` / `device` / `core` / `version`(可选)。请求是**数组**,可一次加载多个;任一项失败整体回滚。

> 动态加载的实例进程重启后不保留。要持久化,用路径 B。

### 路径 B:配置文件 pipeline(开机持久加载)

编辑设备上的 `zettos-ai-engine-config.json`,在 `pipelines` 数组里加/改一项。参考结构:

```json
{
    "name": "my_ocr",
    "type": "ocr",
    "enabled": true,
    "backend": "openvino",            // 或 "rknn"
    "input_format": "image",
    "output_format": "ocr",
    "instance_count": 1,
    "models": {
        "ocr": {
            "path": "<MODEL_DIR>/your_ocr_model",
            "device": "GPU"            // 或 "NPU" / "CPU",按设备
        }
    },
    "runtime": { "device": "GPU", "precision": "INT8" }
}
```

改完重启引擎,模型会在启动时加载。

## 核实

```python
client.status()                          # 看实例是否在列、是否 idle
client.management.list_model_configs()   # 看可配置的模型类型
```

加载后就能用对应能力调用了,见 [`capabilities/`](capabilities/)。
