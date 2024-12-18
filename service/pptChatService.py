#!/usr/bin/env python
# -*- coding:utf-8 -*-
import json

from flask import Response

from models import db
from models.ppt_base import PptBase

from controller.pptChatController import PptChatController
from models.ppt_chat import PptChat
from service.llmService import LLMService
from utils.loggings import loggings
from utils.response_code import RET


class PptChatService(PptChatController):
    basic_prompt = """你是一个PPT设计师，现在用户想要获取一个PPT的基本框架结构，包含了标题，每个章节，子标题的大纲结构，用户将使用这目录结构来组织自己的PPT。
    请根据用户的需求，生成一个PPT的基本框架结构。结构示例如下：
    {
        "title": "PPT标题",
        "subtitle": [
        {
            "title": "章节1",
            "subtitle": [{
                "title": "子标题1",
                "subtitle": []
            }, {
                "title": "子标题2",
                "subtitle": []
            }]
        }]
    }
    请输出一个json格式的结果。
    """
    title_prompt = "请为以下内容起一个标题来概括这段对话，标题要比较简洁明了。以下输入都是在创建一个PPT框架的背景下的。最终直接输出这个标题即可。"

    @classmethod
    def chat_ppt_framework_basic(cls, **kwargs):
        """
            用户输入较短的文字，生成ppt的文字框架
        """
        from flask import g
        user_id = g.user['user_id']
        content = kwargs.get('content')

        try:
            model = LLMService.get_model()
        except Exception as e:
            return {'code': RET.DATAERR, 'message': str(e), 'data': str(e)}

        response = model.chat(messages=cls.get_prompt(cls.basic_prompt, content), stream=True)
        total_response = ''

        def generate():
            nonlocal total_response
            for trunk in response:
                # TODO: 修改为对象方法或工厂方法
                c = trunk.choices[0].delta.content
                total_response += c

                yield json.dumps(c)

            from manage import app
            with app.app_context():

                try:
                    print("结束")
                    print(total_response)
                    # 加入数据库
                    from utils.generate_id import GenerateID

                    ppt_id = GenerateID.create_random_id()
                    chat_root_id = GenerateID.create_random_id()
                    chat_id = GenerateID.create_random_id()

                    title = model.chat(messages=cls.get_title(content), stream=False)

                    db.session.begin_nested()

                    ppt_base_model = PptBase(
                        ppt_id=ppt_id,
                        chat_root_id=chat_root_id,
                        user_id=user_id,
                        title=title,
                        outline=total_response,
                        status=1,
                        gen_type=0,
                    )
                    db.session.add(ppt_base_model)

                    ppt_chat_model = PptChat(
                        chat_parent_id=chat_root_id,
                        chat_id=chat_id,
                        content=kwargs.get('content'),
                        response=total_response,
                        # doc_location=kwargs.get('doc_location'),
                    )
                    db.session.add(ppt_chat_model)
                    db.session.commit()
                except Exception as e:
                    db.session.rollback()
                    loggings.exception(1, e)

        headers = {
            'Content-Type': 'text/event-stream',
            'Cache-Control': 'no-cache',
            'X-Accel-Buffering': 'no',
        }

        return Response(generate(), mimetype="text/event-stream", headers=headers)

    @classmethod
    def get_prompt(cls, prompt, user_message: str) -> list:
        return [{
            "role": "system",
            "content": prompt
        }, {
            "role": "user",
            "content": user_message
        }]

    @classmethod
    def get_title(cls, user_message: str) -> list:
        if len(user_message) > 200:
            user_message = user_message[:200]
        return [{
            "role": "user",
            "content": cls.title_prompt + ' ' + user_message
        }]