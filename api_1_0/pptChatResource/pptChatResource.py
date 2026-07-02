#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.pptChatController import PptChatController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class PptChatResource(Resource):

    # get
    @classmethod
    def get(cls, auto_id=None):
        if auto_id:
            kwargs = {
                'auto_id': auto_id
            }

            res = PptChatController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('auto_id', location='args', required=False, help='auto_id参数类型不正确或缺失')
        parser.add_argument('chat_parent_id', location='args', required=False, help='chat_parent_id参数类型不正确或缺失')
        parser.add_argument('chat_id', location='args', required=False, help='chat_id参数类型不正确或缺失')
        parser.add_argument('content', location='args', required=False, help='content参数类型不正确或缺失')
        parser.add_argument('response', location='args', required=False, help='response参数类型不正确或缺失')
        parser.add_argument('doc_location', location='args', required=False, help='doc_location参数类型不正确或缺失')
        parser.add_argument('create_time', location='args', required=False, help='create_time参数类型不正确或缺失')
        
        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = PptChatController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete
    @classmethod
    def delete(cls, auto_id=None):
        if auto_id:
            kwargs = {
                'auto_id': auto_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = PptChatController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, auto_id):
        if not auto_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('chat_parent_id', location='form', required=False, help='chat_parent_id参数类型不正确或缺失')
        parser.add_argument('chat_id', location='form', required=False, help='chat_id参数类型不正确或缺失')
        parser.add_argument('content', location='form', required=False, help='content参数类型不正确或缺失')
        parser.add_argument('response', location='form', required=False, help='response参数类型不正确或缺失')
        parser.add_argument('doc_location', location='form', required=False, help='doc_location参数类型不正确或缺失')
        parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['auto_id'] = auto_id

        res = PptChatController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        PptChatList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('PptChatList', type=str, location='form', required=False, help='PptChatList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('PptChatList'):
            kwargs['PptChatList'] = json.loads(kwargs['PptChatList'])
            for data in kwargs['PptChatList']:
                for key in []:
                    data.pop(key, None)
            res = PptChatController.add_list(**kwargs)

        else:
            parser.add_argument('chat_parent_id', location='form', required=False, help='chat_parent_id参数类型不正确或缺失')
            parser.add_argument('chat_id', location='form', required=False, help='chat_id参数类型不正确或缺失')
            parser.add_argument('content', location='form', required=False, help='content参数类型不正确或缺失')
            parser.add_argument('response', location='form', required=False, help='response参数类型不正确或缺失')
            parser.add_argument('doc_location', location='form', required=False, help='doc_location参数类型不正确或缺失')
            parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = PptChatController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
