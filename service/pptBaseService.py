#!/usr/bin/env python
# -*- coding:utf-8 -*-
import os

from controller.pptBaseController import PptBaseController


class PptBaseService(PptBaseController):
    upload_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads', 'ppt')

    @classmethod
    def get_ppt_location(cls, user_id: str, ppt_id: str) -> str:
        """
        根据用户ID和PPT ID获取PPT文件的存储路径
        :param user_id: 用户ID
        :param ppt_id: PPT ID
        :return: PPT文件的存储路径，如果文件不存在返回 None
        """
        # 假设文件存储在 uploads/user_id/ppt/ 文件夹下
        ppt_location = os.path.join(cls.upload_dir, 'ppt', str(user_id), f'{ppt_id}.pptx')

        # 检查文件是否存在
        if os.path.exists(ppt_location):
            return ppt_location
        else:
            return None
