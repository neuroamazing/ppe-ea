#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.apiKeyController import ApiKeyController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class ApiKeyResource(Resource):

    # get
    @classmethod
    def get(cls, key_id=None):
        if key_id:
            kwargs = {
                'key_id': key_id
            }

            res = ApiKeyController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('auto_id', location='args', required=False, help='auto_id参数类型不正确或缺失')
        parser.add_argument('key_id', location='args', required=False, help='key_id参数类型不正确或缺失')
        parser.add_argument('user_id', location='args', required=False, help='user_id参数类型不正确或缺失')
        
        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = ApiKeyController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete
    @classmethod
    def delete(cls, key_id=None):
        if key_id:
            kwargs = {
                'key_id': key_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = ApiKeyController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, key_id):
        if not key_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('user_id', location='form', required=False, help='user_id参数类型不正确或缺失')
        parser.add_argument('content', location='form', required=False, help='content参数类型不正确或缺失')
        parser.add_argument('chat_model', location='form', required=False, help='chat_model参数类型不正确或缺失')
        parser.add_argument('settings', location='args', required=False, help='content参数类型不正确或缺失')
        parser.add_argument('update_time', location='form', required=False, help='update_time参数类型不正确或缺失')
        parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['key_id'] = key_id

        res = ApiKeyController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        ApiKeyList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('ApiKeyList', type=str, location='form', required=False, help='ApiKeyList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('ApiKeyList'):
            kwargs['ApiKeyList'] = json.loads(kwargs['ApiKeyList'])
            for data in kwargs['ApiKeyList']:
                for key in []:
                    data.pop(key, None)
            res = ApiKeyController.add_list(**kwargs)

        else:
            parser.add_argument('user_id', location='form', required=False, help='user_id参数类型不正确或缺失')
            parser.add_argument('content', location='form', required=True, help='content参数类型不正确或缺失')
            parser.add_argument('chat_model', location='form', required=False, help='chat_model参数类型不正确或缺失')
            parser.add_argument('settings', location='args', required=False, help='content参数类型不正确或缺失')
            parser.add_argument('update_time', location='form', required=False, help='update_time参数类型不正确或缺失')
            parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = ApiKeyController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
