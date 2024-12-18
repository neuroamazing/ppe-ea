#!/usr/bin/env python
# -*- coding:utf-8 -*-

from flask_restful import Resource, reqparse
from flask import Flask, request, jsonify, send_file
from service.pptBaseService import PptBaseService
from utils import commons
from utils.loggings import loggings
from utils.response_code import RET, error_map_EN


class PptBaseOtherResource(Resource):

    @classmethod
    def download_ppt(cls):
        """
        下载用户生成的PPT文件
        :return: 返回PPT文件给用户进行下载
        """
        # 解析请求参数
        parser = reqparse.RequestParser()
        parser.add_argument('user_id', location='args', required=True, help='user_id 参数类型不正确或缺失')
        parser.add_argument('ppt_id', location='args', required=True, help='ppt_id 参数类型不正确或缺失')

        kwargs = parser.parse_args()

        # 获取参数
        user_id = kwargs.get('user_id')
        ppt_id = kwargs.get('ppt_id')

        try:
            # 获取PPT文件的存储路径
            ppt_location = PptBaseService.get_ppt_location(user_id, ppt_id)

            if not ppt_location:
                return jsonify(code=RET.NODATA, message="PPT 文件不存在", data={})

            # 使用 Flask 的 send_file 发送文件
            return send_file(ppt_location, as_attachment=True, download_name=f"{ppt_id}.pptx")

        except Exception as e:
            # 记录异常
            loggings.exception(f"Error occurred while downloading PPT: {e}")
            return jsonify(code=RET.IOERR, message="系统异常，请稍后再试", data={'error': str(e)})

    @classmethod
    def get_chat_list(cls):
        res = PptBaseService.get_chat_list()
        return jsonify(code=res['code'], message=res['message'], data=res['data'])
