#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.verifyCodeController import VerifyCodeController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class VerifyCodeResource(Resource):

    # get
    @classmethod
    def get(cls, verify_code_id=None):
        if verify_code_id:
            kwargs = {
                'verify_code_id': verify_code_id
            }

            res = VerifyCodeController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('verify_code_id', location='args', required=False, help='verify_code_id参数类型不正确或缺失')
        parser.add_argument('verify_code', location='args', required=False, help='verify_code参数类型不正确或缺失')
        
        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = VerifyCodeController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete
    @classmethod
    def delete(cls, verify_code_id=None):
        if verify_code_id:
            kwargs = {
                'verify_code_id': verify_code_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = VerifyCodeController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, verify_code_id):
        if not verify_code_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('verify_code', location='form', required=False, help='verify_code参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['verify_code_id'] = verify_code_id

        res = VerifyCodeController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        VerifyCodeList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('VerifyCodeList', type=str, location='form', required=False, help='VerifyCodeList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('VerifyCodeList'):
            kwargs['VerifyCodeList'] = json.loads(kwargs['VerifyCodeList'])
            for data in kwargs['VerifyCodeList']:
                for key in []:
                    data.pop(key, None)
            res = VerifyCodeController.add_list(**kwargs)

        else:
            parser.add_argument('verify_code', location='form', required=False, help='verify_code参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = VerifyCodeController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
