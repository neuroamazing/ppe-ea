#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.pptBaseController import PptBaseController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class PptBaseResource(Resource):

    # get
    @classmethod
    def get(cls, ppt_id=None):
        if ppt_id:
            kwargs = {
                'ppt_id': ppt_id
            }

            res = PptBaseController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('auto_id', location='args', required=False, help='auto_id参数类型不正确或缺失')
        parser.add_argument('ppt_id', location='args', required=False, help='ppt_id参数类型不正确或缺失')
        parser.add_argument('chat_root_id', location='args', required=False, help='chat_root_id参数类型不正确或缺失')
        parser.add_argument('user_id', location='args', required=False, help='user_id参数类型不正确或缺失')
        parser.add_argument('title', location='args', required=False, help='title参数类型不正确或缺失')
        parser.add_argument('ppt_location', location='args', required=False, help='ppt_location参数类型不正确或缺失')
        parser.add_argument('doc_location', location='args', required=False, help='doc_location参数类型不正确或缺失')
        parser.add_argument('status', location='args', required=False, help='status参数类型不正确或缺失')
        parser.add_argument('gen_type', location='args', required=False, help='gen_type参数类型不正确或缺失')
        parser.add_argument('create_time', location='args', required=False, help='create_time参数类型不正确或缺失')
        parser.add_argument('is_deleted', location='args', required=False, help='is_deleted参数类型不正确或缺失')
        
        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = PptBaseController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete
    @classmethod
    def delete(cls, ppt_id=None):
        if ppt_id:
            kwargs = {
                'ppt_id': ppt_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = PptBaseController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, ppt_id):
        if not ppt_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('chat_root_id', location='form', required=False, help='chat_root_id参数类型不正确或缺失')
        parser.add_argument('user_id', location='form', required=False, help='user_id参数类型不正确或缺失')
        parser.add_argument('title', location='form', required=False, help='title参数类型不正确或缺失')
        parser.add_argument('ppt_location', location='form', required=False, help='ppt_location参数类型不正确或缺失')
        parser.add_argument('doc_location', location='form', required=False, help='doc_location参数类型不正确或缺失')
        parser.add_argument('status', location='form', required=False, help='status参数类型不正确或缺失')
        parser.add_argument('gen_type', location='form', required=False, help='gen_type参数类型不正确或缺失')
        parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['ppt_id'] = ppt_id

        res = PptBaseController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        PptBaseList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('PptBaseList', type=str, location='form', required=False, help='PptBaseList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('PptBaseList'):
            kwargs['PptBaseList'] = json.loads(kwargs['PptBaseList'])
            for data in kwargs['PptBaseList']:
                for key in []:
                    data.pop(key, None)
            res = PptBaseController.add_list(**kwargs)

        else:
            parser.add_argument('chat_root_id', location='form', required=False, help='chat_root_id参数类型不正确或缺失')
            parser.add_argument('user_id', location='form', required=False, help='user_id参数类型不正确或缺失')
            parser.add_argument('title', location='form', required=False, help='title参数类型不正确或缺失')
            parser.add_argument('ppt_location', location='form', required=False, help='ppt_location参数类型不正确或缺失')
            parser.add_argument('doc_location', location='form', required=False, help='doc_location参数类型不正确或缺失')
            parser.add_argument('status', location='form', required=False, help='status参数类型不正确或缺失')
            parser.add_argument('gen_type', location='form', required=False, help='gen_type参数类型不正确或缺失')
            parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = PptBaseController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
