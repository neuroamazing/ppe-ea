#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Resource, reqparse

from service.pptChatService import PptChatService
from utils import commons


class PptChatOtherResource(Resource):
    @classmethod
    def chat_ppt_framework_basic(cls):
        parser = reqparse.RequestParser()
        parser.add_argument('content', location='form', required=True, help='content参数类型不正确或缺失')
        parser.add_argument('ppt_id', location='form', required=False, help='ppt_id参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        return PptChatService.chat_ppt_framework_basic(**kwargs)

    @classmethod
    def get_chat_history(cls):
        parser = reqparse.RequestParser()
        parser.add_argument('ppt_id', location='args', required=False, help='ppt_id参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        return PptChatService.get_chat_history(**kwargs)
