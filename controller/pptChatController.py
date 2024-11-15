#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.ppt_chat import PptChat
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings


class PptChatController(PptChat):

    # add
    @classmethod
    def add(cls, **kwargs):
        
        try:
            model = PptChat(
                chat_parent_id=kwargs.get('chat_parent_id'),
                chat_id=kwargs.get('chat_id'),
                content=kwargs.get('content'),
                response=kwargs.get('response'),
                doc_location=kwargs.get('doc_location'),
                create_time=kwargs.get('create_time'),
                
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'auto_id': model.auto_id,
                
            }
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # get
    @classmethod
    def get(cls, **kwargs):
        try:
            filter_list = []
            if kwargs.get('auto_id'):
                filter_list.append(cls.auto_id == kwargs['auto_id'])
            else:
                if kwargs.get('auto_id') is not None:
                    filter_list.append(cls.auto_id == kwargs.get('auto_id'))
                if kwargs.get('chat_parent_id'):
                    filter_list.append(cls.chat_parent_id == kwargs.get('chat_parent_id'))
                if kwargs.get('chat_id'):
                    filter_list.append(cls.chat_id == kwargs.get('chat_id'))
                if kwargs.get('content'):
                    filter_list.append(cls.content == kwargs.get('content'))
                if kwargs.get('response'):
                    filter_list.append(cls.response == kwargs.get('response'))
                if kwargs.get('doc_location'):
                    filter_list.append(cls.doc_location == kwargs.get('doc_location'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            ppt_chat_info = db.session.query(cls).filter(*filter_list)
            
            count = ppt_chat_info.count()
            pages = math.ceil(count / size)
            ppt_chat_info = ppt_chat_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(ppt_chat_info)
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'totalCount': count, 'totalPage': pages, 'data': results}
            
        except Exception as e:
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # delete
    @classmethod
    def delete(cls, **kwargs):
        try:
            filter_list = []
            if kwargs.get('auto_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('auto_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.auto_id == primary_key)
                filter_list.append(or_(*primary_key_list))
                
            else:
                if kwargs.get('auto_id') is not None:
                    filter_list.append(cls.auto_id == kwargs.get('auto_id'))
                if kwargs.get('chat_parent_id'):
                    filter_list.append(cls.chat_parent_id == kwargs.get('chat_parent_id'))
                if kwargs.get('chat_id'):
                    filter_list.append(cls.chat_id == kwargs.get('chat_id'))
                if kwargs.get('content'):
                    filter_list.append(cls.content == kwargs.get('content'))
                if kwargs.get('response'):
                    filter_list.append(cls.response == kwargs.get('response'))
                if kwargs.get('doc_location'):
                    filter_list.append(cls.doc_location == kwargs.get('doc_location'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                
            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'auto_id': []
            }
            for query_model in res.all():
                results['auto_id'].append(query_model.auto_id)

            res.delete()
            db.session.commit()

            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}

        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # update
    @classmethod
    def update(cls, **kwargs):
        try:
            
            
            filter_list = []
            filter_list.append(cls.auto_id == kwargs.get('auto_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'auto_id': res.first().auto_id,
                
                }
                
                res.update(kwargs)
                db.session.commit()
            else:
                results = {
                    'error': 'data dose not exist'
                }
            
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}

        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()

    # batch add
    @classmethod
    def add_list(cls, **kwargs):
        param_list = kwargs.get('PptChatList')
        model_list = []
        for param_dict in param_list:
            
            model = PptChat(
                chat_parent_id=param_dict.get('chat_parent_id'),
                chat_id=param_dict.get('chat_id'),
                content=param_dict.get('content'),
                response=param_dict.get('response'),
                doc_location=param_dict.get('doc_location'),
                create_time=param_dict.get('create_time'),
                
            )
            model_list.append(model)
        
        try:
            db.session.add_all(model_list)
            db.session.commit()
            results = {
                'added_records': [],
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            for model in model_list:
                added_record = {}
                added_record['auto_id'] = model.auto_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
