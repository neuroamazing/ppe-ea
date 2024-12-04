#!/usr/bin/env python
# -*- coding:utf-8 -*-
import os
import shutil
import uuid
import logging
from datetime import datetime
from typing import List
from utils.generate_id import GenerateID
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from models.resource import Resource
from controller.resourceController import ResourceController


# 设置日志记录
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)


class ResourceService(ResourceController):
    def __init__(self, db_url: str, upload_dir: str):
        """
        初始化 ResourceService 类
        :param db_url: 数据库连接URL
        :param upload_dir: 上传文件的目录
        """
        self.engine = create_engine(db_url)
        self.Session = sessionmaker(bind=self.engine)
        self.upload_dir = upload_dir
        if not os.path.exists(upload_dir):
            os.makedirs(upload_dir)

    @classmethod
    def add_or_update_resource(cls, user_id: str, file: object) -> str:
        """
        添加或更新资源，若资源已存在则更新，若不存在则添加。
        :param user_id: 用户ID
        :param file: 上传的文件对象
        :return: 资源ID
        """
        try:
            # 获取文件扩展名并确定资源类型
            file_extension = os.path.splitext(file.filename)[1].lower()
            resource_type = cls._get_resource_type(file_extension)

            # 生成文件的存储路径
            file_location = cls.get_file_location(file, file_extension)

            # 保存文件到指定目录
            file.save(file_location)
            logger.info(f"File uploaded and saved to {file_location}")

            # 检查资源是否已存在
            resource = cls._get_existing_resource(user_id, file_location)

            if resource:
                # 如果资源已存在，则更新资源信息
                resource.resource_type = resource_type
                resource.location = file_location
                resource.create_time = datetime.utcnow()  # 更新为上传时间
                action = "updated"
            else:
                # 如果资源不存在，则生成新的资源ID
                resource_id = GenerateID.create_random_id()  # 使用 GenerateID 生成随机ID
                new_resource = Resource(
                    resource_id=resource_id,
                    user_id=user_id,
                    location=file_location,
                    resource_type=resource_type,
                    create_time=datetime.utcnow(),
                    is_deleted=0
                )
                session = cls.Session()
                session.add(new_resource)
                session.commit()
                logger.info(f"Resource added with ID: {resource_id}")
                return resource_id, "added"

            # 提交更改
            session = cls.Session()
            session.commit()
            logger.info(f"Resource with location {file_location} has been {action}.")
            return resource.resource_id, action

        except Exception as e:
            logger.error(f"Error adding or updating resource: {e}")
            raise e

    @staticmethod
    def _get_existing_resource(user_id: str, location: str) -> Resource:
        """
        查找已存在的资源（根据用户ID和文件路径）
        :param user_id: 用户ID
        :param location: 文件路径
        :return: 如果资源存在则返回资源对象，否则返回None
        """
        session = ResourceService.Session()
        try:
            resource = session.query(Resource).filter_by(user_id=user_id, location=location, is_deleted=0).first()
            return resource
        except Exception as e:
            logger.error(f"Error checking if resource exists: {e}")
            raise e
        finally:
            session.close()

    @classmethod
    def _get_resource_type(cls, file_extension: str) -> int:
        """
        根据文件扩展名确定资源类型
        :param file_extension: 文件扩展名
        :return: 资源类型
        """
        image_types = ['.jpg', '.png', '.jpeg', '.gif']
        video_types = ['.mp4', '.avi', '.mov']

        if file_extension in image_types:
            return 1  # 图片类型
        elif file_extension in video_types:
            return 2  # 视频类型
        else:
            logger.error(f"Unsupported file type: {file_extension}")
            raise ValueError("Unsupported file type")

    @classmethod
    def get_file_location(cls, file, file_extension: str) -> str:
        """
        根据上传的文件生成存储路径
        :param file: 上传的文件对象
        :param file_extension: 文件扩展名
        :return: 文件的存储路径
        """
        # 使用当前时间戳来生成文件名
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S%f")
        new_file_name = f"{timestamp}{file_extension}"
        file_location = os.path.join(cls.upload_dir, new_file_name)

        logger.info(f"Generated file location: {file_location}")
        return file_location

    @classmethod
    def delete_resource(cls, resource_id: str) -> bool:
        """
        删除资源，实际上将其标记为删除而不是物理删除
        :param resource_id: 资源ID
        :return: 是否删除成功
        """
        try:
            session = cls.Session()
            resource = session.query(Resource).filter_by(resource_id=resource_id).first()

            if not resource:
                logger.warning(f"Resource not found with ID: {resource_id}")
                return False

            resource.is_deleted = 1  # 标记为删除
            session.commit()
            logger.info(f"Resource with ID {resource_id} marked as deleted.")
            return True
        except Exception as e:
            session.rollback()
            logger.error(f"Error deleting resource: {e}")
            return False
        finally:
            session.close()