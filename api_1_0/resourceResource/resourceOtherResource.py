#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Resource, reqparse
from flask import Flask, request, jsonify
from service.resourceService import ResourceService
from utils import commons


class ResourceOtherResource(Resource):
    @classmethod
    def upload_resource(cls):

        parser = reqparse.RequestParser()
        parser.add_argument('user_id', location='form', required=True, help='user_id参数类型不正确或缺失')
        parser.add_argument('resource_id', location='form', required=False, help='resource_id参数类型不正确或缺失')

        kwargs = parser.parse_args()
        kwargs = commons.put_remove_none(**kwargs)

        kwargs['file'] = request.files['file']

        # 调用添加或更新资源方法
        res = ResourceService.add_or_update_resource(**kwargs)

        return jsonify(code=res['code'], message=res['message'], data=res['data'])
