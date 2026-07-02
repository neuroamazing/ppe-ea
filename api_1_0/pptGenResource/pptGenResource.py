#!/usr/bin/env python
# -*- coding:utf-8 -*- 

from flask_restful import Resource, reqparse
from flask import jsonify

from controller.pptGenController import PptGenController
from utils import commons
from utils.response_code import RET, error_map_EN
import json


class PptGenResource(Resource):

    # get
    @classmethod
    def get(cls, gen_id=None):
        if gen_id:
            kwargs = {
                'gen_id': gen_id
            }

            res = PptGenController.get(**kwargs)
            if res['code'] == RET.OK:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])
            else:
                return jsonify(code=res['code'], message=res['message'], data=res['data'])

        parser = reqparse.RequestParser()
        parser.add_argument('auto_id', location='args', required=False, help='auto_id参数类型不正确或缺失')
        parser.add_argument('gen_id', location='args', required=False, help='gen_id参数类型不正确或缺失')
        parser.add_argument('ppt_id', location='args', required=True, help='ppt_id参数类型不正确或缺失')
        parser.add_argument('template_id', location='args', required=False, help='template_id参数类型不正确或缺失')
        parser.add_argument('location', location='args', required=False, help='location参数类型不正确或缺失')
        parser.add_argument('create_time', location='args', required=False, help='create_time参数类型不正确或缺失')
        parser.add_argument('update_time', location='args', required=False, help='update_time参数类型不正确或缺失')
        parser.add_argument('is_deleted', location='args', required=False, help='is_deleted参数类型不正确或缺失')
        
        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = PptGenController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'], totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data']) 

    # delete
    @classmethod
    def delete(cls, gen_id=None):
        if gen_id:
            kwargs = {
                'gen_id': gen_id
            }

        else:
            return jsonify(code=RET.PARAMERR, message=error_map_EN[RET.PARAMERR], data='id不能为空')

        res = PptGenController.delete(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # put
    @classmethod
    def put(cls, gen_id):
        if not gen_id:
            return jsonify(code=RET.NODATA, message='primary key missed', error='primary key missed')

        parser = reqparse.RequestParser()
        parser.add_argument('ppt_id', location='form', required=False, help='ppt_id参数类型不正确或缺失')
        parser.add_argument('template_id', location='form', required=False, help='template_id参数类型不正确或缺失')
        parser.add_argument('location', location='form', required=False, help='location参数类型不正确或缺失')
        parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
        parser.add_argument('update_time', location='form', required=False, help='update_time参数类型不正确或缺失')
        
        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)
        kwargs['gen_id'] = gen_id

        res = PptGenController.update(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    # add
    @classmethod
    def post(cls):
        '''
        PptGenList: Pass in values in JSON format to batch add
        eg.[{k1:v1,k2:v2,...},...]
        '''
        parser = reqparse.RequestParser()
        parser.add_argument('PptGenList', type=str, location='form', required=False, help='PptGenList参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        if kwargs.get('PptGenList'):
            kwargs['PptGenList'] = json.loads(kwargs['PptGenList'])
            for data in kwargs['PptGenList']:
                for key in []:
                    data.pop(key, None)
            res = PptGenController.add_list(**kwargs)

        else:
            parser.add_argument('ppt_id', location='form', required=False, help='ppt_id参数类型不正确或缺失')
            parser.add_argument('template_id', location='form', required=False, help='template_id参数类型不正确或缺失')
            parser.add_argument('location', location='form', required=False, help='location参数类型不正确或缺失')
            parser.add_argument('create_time', location='form', required=False, help='create_time参数类型不正确或缺失')
            parser.add_argument('update_time', location='form', required=False, help='update_time参数类型不正确或缺失')
            
            kwargs = parser.parse_args()
            kwargs = commons.put_remove_none(**kwargs)

            res = PptGenController.add(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])

    @classmethod
    def get_ppt(cls):

        parser = reqparse.RequestParser()
        parser.add_argument('ppt_id', location='args', required=True, help='ppt_id参数类型不正确或缺失')

        parser.add_argument('Page', location='args', required=False, help='Page参数类型不正确或缺失')
        parser.add_argument('Size', location='args', required=False, help='Size参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        res = PptGenController.get(**kwargs)
        if res['code'] == RET.OK:
            return jsonify(code=res['code'], message=res['message'], data=res['data'], totalPage=res['totalPage'],
                           totalCount=res['totalCount'])
        else:
            return jsonify(code=res['code'], message=res['message'], data=res['data'])
