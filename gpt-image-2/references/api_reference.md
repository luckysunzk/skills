# GPT Image 2 API 参考文档

## 基本信息

- **Base URL**: `https://api.xiaow365.com`
- **认证方式**: Bearer Token (API Key)
- **API Key**: `sk-YfuC62hr8MGPknBUCU9I93lxKdKzc42aQbiQnkIhP5Fksgo0`

## API 端点

### 1. 图片生成 (Text-to-Image)

**端点**: `POST /v1/images/generations`

**请求头**:
```
Authorization: Bearer <API_KEY>
Content-Type: application/json
```

**请求体**:
```json
{
  "model": "gpt-image-2",
  "prompt": "图片描述文字",
  "n": 1,
  "size": "1024x1024",
  "response_format": "b64_json"
}
```

**参数说明**:
| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| model | string | ✅ | 模型名称，固定为 `gpt-image-2` |
| prompt | string | ✅ | 图片描述，支持中英文 |
| n | integer | ❌ | 生成数量，默认 1 |
| size | string | ❌ | 图片尺寸，默认 `1024x1024` |
| response_format | string | ❌ | 返回格式，`b64_json` 或 `url` |

**支持的尺寸**:
- `256x256` - 小尺寸正方形
- `512x512` - 中等尺寸正方形
- `1024x1024` - 大尺寸正方形
- `1536x1024` - 横版宽图
- `1024x1536` - 竖版高图

**响应示例**:
```json
{
  "data": [
    {
      "b64_json": "<base64编码的图片数据>",
      "url": "<图片URL（如果有）>"
    }
  ],
  "created": 1713772800
}
```

---

### 2. 图片编辑 (Image-to-Image / Edit)

**端点**: `POST /v1/images/edits`

**请求头**:
```
Authorization: Bearer <API_KEY>
```

**请求体** (multipart/form-data):
| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| image | file | ✅ | 输入图片文件 (PNG/JPG/WEBP等) |
| model | string | ✅ | 模型名称，固定为 `gpt-image-2` |
| prompt | string | ✅ | 编辑指令 |
| n | integer | ❌ | 生成数量，默认 1 |
| size | string | ❌ | 输出尺寸，默认 `1024x1024` |
| response_format | string | ❌ | 返回格式 |

**支持的输入图片格式**: PNG, JPG, JPEG, GIF, WEBP

---

## 错误代码

| HTTP 状态码 | 说明 | 解决方案 |
|-------------|------|----------|
| 200 | 成功 | - |
| 400 | 请求参数错误 | 检查 prompt 和参数格式 |
| 401 | 认证失败 | 检查 API Key 是否正确 |
| 413 | 图片过大 | 减小输入图片尺寸 |
| 429 | 请求过于频繁 | 降低请求频率 |
| 500 | 服务器内部错误 | 重试请求 |

---

## 使用示例

### cURL 示例

**文生图**:
```bash
curl -X POST https://api.xiaow365.com/v1/images/generations \
  -H "Authorization: Bearer sk-YfuC62hr8MGPknBUCU9I93lxKdKzc42aQbiQnkIhP5Fksgo0" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gpt-image-2",
    "prompt": "一只可爱的橘猫坐在窗台上",
    "n": 1,
    "size": "1024x1024",
    "response_format": "b64_json"
  }'
```

**图生图编辑**:
```bash
curl -X POST https://api.xiaow365.com/v1/images/edits \
  -H "Authorization: Bearer sk-YfuC62hr8MGPknBUCU9I93lxKdKzc42aQbiQnkIhP5Fksgo0" \
  -F "image=@input.png" \
  -F "model=gpt-image-2" \
  -F "prompt=把背景换成蓝色天空" \
  -F "size=1024x1024"
```

### Python 示例

```python
import requests
import base64

API_KEY = "sk-YfuC62hr8MGPknBUCU9I93lxKdKzc42aQbiQnkIhP5Fksgo0"
BASE_URL = "https://api.xiaow365.com"

# 文生图
response = requests.post(
    f"{BASE_URL}/v1/images/generations",
    headers={"Authorization": f"Bearer {API_KEY}"},
    json={
        "model": "gpt-image-2",
        "prompt": "日落时分的海滩风景",
        "size": "1024x1024",
        "response_format": "b64_json"
    }
)

# 获取结果
data = response.json()
image_b64 = data["data"][0]["b64_json"]
image_bytes = base64.b64decode(image_b64)

# 保存图片
with open("sunset.png", "wb") as f:
    f.write(image_bytes)
```
