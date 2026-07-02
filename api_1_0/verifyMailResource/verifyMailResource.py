#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.verifyMailController import VerifyMailController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class VerifyMailResource(Resource):

    # get
    @classmethod
    def get(cls, mail_verify_id=None):
        if mail_verify_id:
            kwargs = {
                'mail_verify_id': mail_verify_id
            }

            res = VerifyMailController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('mail_verify_id', location='args', required=False, help='mail_verify_id参数类型不正确或缺失')
        
        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = VerifyMailController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete
    @classmethod
    def delete(cls, mail_verify_id=None):
        if mail_verify_id:
            kwargs = {
                'mail_verify_id': mail_verify_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = VerifyMailController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, mail_verify_id):
        if not mail_verify_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('mail_verify_code', location='form', required=False, help='mail_verify_code参数类型不正确或缺失')
        parser.add_argument('mail', location='form', required=False, help='mail参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['mail_verify_id'] = mail_verify_id

        res = VerifyMailController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        VerifyMailList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('VerifyMailList', type=str, location='form', required=False, help='VerifyMailList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('VerifyMailList'):
            kwargs['VerifyMailList'] = json.loads(kwargs['VerifyMailList'])
            for data in kwargs['VerifyMailList']:
                for key in []:
                    data.pop(key, None)
            res = VerifyMailController.add_list(**kwargs)

        else:
            parser.add_argument('mail_verify_code', location='form', required=True, help='mail_verify_code参数类型不正确或缺失')
            parser.add_argument('mail', location='form', required=False, help='mail参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = VerifyMailController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
