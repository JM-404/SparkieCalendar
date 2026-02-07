# 前言-模型兼容性（必读）

## 模型兼容

我们的API，完全兼容OpenAI接口协议，支持无缝对接各种支持OpenAI接口的应用。
> 注意： 所有聊天模型（包括非OpenAI模型）都支持OpenAI官方库，请求url和格式请都遵循OpenAI的请求方式。
参考：[官方开发文档](https://platform.openai.com/docs/introduction/overview)

|聊天接口类型|接口地址|接口说明|
|--|--|--|
|OpenAi通用格式|/v1/chat/completions|可请求本站所有chat类型模型(包括非OpenAI模型)|
|OpenAi新的格式|/v1/responses|仅部分OpenAI新模型支持，建议使用上方通用格式|
|Claude原生格式|/v1/messages|只能请求支持claude原生格式的模型，其他模型请求将:无可用|
|Gemini原生格式|/v1beat/models/...|只能请求Gemini模型，其他模型请求将:无可用，参数统一使用小驼峰命名，例如imageSize(正确)、image_size（错误）|

## 身份认证

所有 API 请求都应在 HTTP `Header` 请求头中包含您的API密钥（令牌KEY）如下所示：

|数据格式|Header传参|
|--|--|
|OpenAI通用格式|Authorization: Bearer sk-xxx|
|Claude原生格式|x-api-key: sk-xxx<br>anthropic-version: 2023-06-01|
|Gemini原生格式|x-goog-api-key: sk-xxx|

## API地址

请在我们的`API网站` -> `控制台` 中查看当前站点的API地址。

> 切勿绑错API地址和KEY 以免造成请求失败而无法排查原因。

## 参考资料

- [OpenAI官方开发文档](https://platform.openai.com/docs/api-reference/introduction)
- [Cluade官方开发文档-需翻墙](https://docs.anthropic.com/en/docs/about-claude/models)
- [Gemini官方开发文档](https://ai.google.dev/models/gemini?hl=zh-cn)

# OpenAI官方SDK使用教程

:::tip
我们的API，完全兼容OpenAI接口协议，支持无缝对接各种支持OpenAI接口的应用。
注意： 所有聊天模型（包括非openai模型）都支持openai官方库，请求url和格式请都遵循openai的请求方式。
参考：[官方开发文档](https://platform.openai.com/docs/introduction/overview)

Cluade模型同时支持官方与OpenAi两种请求方式。

请求接口时将 `https://api.openai.com` 改为我们的API地址（在 `API网站` -> `控制台` 中可查看API地址） 
你的KEY要与API网站对应，千万别将混合站点与官转站点弄混了。
:::

## OpenAi官方python库

> [官方项目地址](https://github.com/openai/openai-python)
> ⚠️ 注意：请将openai库升级到1.25+版本或最新版本，否则调用出错不提供任何帮助。

### 安装

```sh
pip install openai
```

### 请求示例：

注意：`base_url`需要传入`/v1/`后缀。

```python
import os
import openai

openai.api_key = "您的apikey"

openai.base_url = "https://api.gpt.ge/v1/"
openai.default_headers = {"x-foo": "true"}

completion = openai.chat.completions.create(
    model="gpt-4.1-mini",
    messages=[
        {
            "role": "user",
            "content": "Hello world!",
        },
    ],
)
print(completion.choices[0].message.content)

# 正常会输出结果：Hello there! How can I assist you today ?
```

## OpenAi官方node库

> [官方项目地址](https://github.com/openai/openai-node)
> ⚠️ 注意：请将openai库升级到最新版本，否则调用出错不提供任何帮助。

### 安装

```sh
npm install openai
```

### 请求示例：

注意：`base_url`需要传入`/v1`后缀。

```js
const { Configuration, OpenAIApi } = require("openai");

const configuration = new Configuration({
  apiKey: "您的apikey",
  basePath: "https://api.gpt.ge/v1"
});
const openai = new OpenAIApi(configuration);

const chatCompletion = await openai.createChatCompletion({
  model: "gpt-3.5-turbo",
  messages: [{role: "user", content: "Hello world"}],
});

console.log(chatCompletion.data.choices[0].message.content);
```

# 高并发批量请求示例

有些用户不知道如何进行大批量的快速请求API。提供一个简单的python示例

:::tip
python的httpx请求效率远不如aiohttp，建议使用aiohttp进行并发请求。
:::

### 安装依赖

```sh
pip install asyncio
pip install aiohttp
```

### 请求示例

该示例为无限循环并发请求，可以边请求边写入存储。

如果是一次性并发请求完后统一写入，请自行修改脚本（一般不推荐这样做，openai官方都无法保证请求过程不会出现错误，需要处理好错误问题，以免影响最后的存储工作）

```python
import asyncio
import aiohttp

API_KEY = 'Your ApiKey'

BASE_URL = "https://api.gpt.ge/v1/"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}

async def create_completion(session):
    try:
        async with session.post(
            url=f"{BASE_URL}chat/completions",
            json={
                "model": "gpt-4o",
                "max_tokens":4000,
                "temperature": 0.5,
                # "top_p": 0.5,
                "messages": [{"role": "user", "content": "你是谁"}],
            },
            headers=headers
        ) as response:
            if response.status == 200:
                result = await response.json()
                # 打印结果
                # 请自行处理请求结果的存储。
                print(result['choices'][0]['message']['content'])
            else:
                print(f"请求失败，状态码: {response.status}")
    except Exception as e:
        print(f"请求发生异常: {e}")

async def main():
    max_limits = 2000  # 设置一个合理的并发请求数，请不要超过5000，可以开多个脚本同时跑，效率更高！
    async with aiohttp.ClientSession() as session:
        while True:
            tasks = [create_completion(session) for _ in range(max_limits)]
            await asyncio.gather(*tasks)
            await asyncio.sleep(1)  # 控制请求间隔

if __name__ == "__main__":
    asyncio.run(main())
```

该脚本 一分钟跑几千个请求没问题，如果觉得不够，可以多个python脚本同时跑。不要在一个脚本中发起过多请求，容易造成tcp连接堆积，会频繁被服务器断开请求。

