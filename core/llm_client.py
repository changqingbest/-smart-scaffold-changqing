import os
from typing import Optional

from openai import OpenAI


class DeepSeekClient:
    """DeepSeek API 客户端，兼容 OpenAI 格式"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("DEEPSEEK_API_KEY")
        if not self.api_key or self.api_key == "your_deepseek_api_key_here":
            raise ValueError(
                "未配置 DeepSeek API Key。请执行以下操作之一:\n"
                "1. 创建 .env 文件并填写 DEEPSEEK_API_KEY=你的密钥\n"
                "2. 设置环境变量 DEEPSEEK_API_KEY\n"
                "3. 运行时传入 --api-key 参数\n"
                "密钥获取: https://platform.deepseek.com/api_keys"
            )

        self.base_url = base_url or os.getenv(
            "DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1"
        )
        self.model = model or os.getenv("DEEPSEEK_MODEL", "deepseek-chat")

        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def chat(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 4096,
    ) -> str:
        """调用 DeepSeek Chat API"""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return response.choices[0].message.content or ""
