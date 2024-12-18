#!/usr/bin/env python
# -*- coding:utf-8 -*-
from typing import Tuple

from openai import OpenAI
from openai.types.chat import ChatCompletionMessage


class DeepSeekModel:
    max_tokens = 4096
    temperature = 0.8
    base_url = "https://api.deepseek.com"

    def __init__(self, api_key: str):
        self.api_key = api_key
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def chat(self,
             messages: list,
             model: str = 'deepseek-chat',
             stream: bool = False,
             max_tokens: int = None,
             temperature: float = None) -> str:
        """
            Chat with the DeepSeek LLM
        :param model : model name
        :param messages: list of messages
        :param stream: stream
        :param max_tokens: max tokens
        :param temperature: temperature
        """
        response = self.client.chat.completions.create(
            model=model,
            messages=messages,
            stream=stream,
            max_tokens=self.max_tokens if max_tokens is None else max_tokens,
            temperature=self.temperature if temperature is None else temperature,
        )
        if stream:
            return response

        return response.choices[0].message.content

    @classmethod
    def get_response(cls, response, stream=True):
        if stream:
            return response.choices[0].delta.content
        else:
            return response.choices[0].message.content
