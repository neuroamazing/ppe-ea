#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.ssoUserController import SsoUserController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class SsoUserResource(Resource):

    # get
    @classmethod
    def get(cls, user_id=None):
        if user_id:
            kwargs = {
                'user_id': user_id
            }

            res = SsoUserController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('user_id', location='args', required=False, help='user_id参数类型不正确或缺失')
        parser.add_argument('account', location='args', required=False, help='account参数类型不正确或缺失')

        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = SsoUserController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete

    @classmethod
    def delete(cls, user_id=None):
        if user_id:
            kwargs = {
                'user_id': user_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = SsoUserController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, user_id):
        if not user_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('role_id', location='form', required=False, help='role_id参数类型不正确或缺失')
        parser.add_argument('account', location='form', required=False, help='account参数类型不正确或缺失')
        parser.add_argument('user_name', location='form', required=False, help='user_name参数类型不正确或缺失')
        parser.add_argument('email', location='form', required=False, help='email参数类型不正确或缺失')
        parser.add_argument('phone', location='args', required=False, help='phone参数类型不正确或缺失')
        parser.add_argument('open_id', location='form', required=False, help='open_id参数类型不正确或缺失')
        parser.add_argument('head_pic', location='form', required=False, help='head_pic参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['user_id'] = user_id

        res = SsoUserController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        SsoUserList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('SsoUserList', type=str, location='form', required=False, help='SsoUserList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('SsoUserList'):
            kwargs['SsoUserList'] = json.loads(kwargs['SsoUserList'])
            for data in kwargs['SsoUserList']:
                for key in ['password']:
                    data.pop(key, None)
            res = SsoUserController.add_list(**kwargs)

        else:
            parser.add_argument('role_id', location='form', required=False, help='role_id参数类型不正确或缺失')
            parser.add_argument('account', location='form', required=True, help='account参数类型不正确或缺失')
            parser.add_argument('password', location='form', required=True, help='password参数类型不正确或缺失')
            parser.add_argument('user_name', location='form', required=False, help='user_name参数类型不正确或缺失')
            parser.add_argument('email', location='form', required=False, help='email参数类型不正确或缺失')
            parser.add_argument('phone', location='args', required=False, help='phone参数类型不正确或缺失')
            parser.add_argument('valid_type', location='form', required=False, help='valid_type参数类型不正确或缺失')
            parser.add_argument('user_type', location='form', required=False, help='user_type参数类型不正确或缺失')
            parser.add_argument('open_id', location='form', required=False, help='open_id参数类型不正确或缺失')
            parser.add_argument('head_pic', location='form', required=False, help='head_pic参数类型不正确或缺失')
            parser.add_argument('status', location='form', required=False, help='status参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = SsoUserController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
