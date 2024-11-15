#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.ppt_base import PptBase
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings


class PptBaseController(PptBase):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        ppt_id = GenerateID.create_random_id()
        
        try:
            model = PptBase(
                ppt_id=ppt_id,
                chat_root_id=kwargs.get('chat_root_id'),
                user_id=kwargs.get('user_id'),
                title=kwargs.get('title'),
                ppt_location=kwargs.get('ppt_location'),
                doc_location=kwargs.get('doc_location'),
                status=kwargs.get('status'),
                gen_type=kwargs.get('gen_type'),
                create_time=kwargs.get('create_time'),
                
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'ppt_id': model.ppt_id,
                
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
            filter_list = [cls.is_deleted == 0]
            if kwargs.get('ppt_id'):
                filter_list.append(cls.ppt_id == kwargs['ppt_id'])
            else:
                if kwargs.get('chat_root_id'):
                    filter_list.append(cls.chat_root_id == kwargs.get('chat_root_id'))
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))
                if kwargs.get('title'):
                    filter_list.append(cls.title == kwargs.get('title'))
                if kwargs.get('ppt_location'):
                    filter_list.append(cls.ppt_location == kwargs.get('ppt_location'))
                if kwargs.get('doc_location'):
                    filter_list.append(cls.doc_location == kwargs.get('doc_location'))
                if kwargs.get('status') is not None:
                    filter_list.append(cls.status == kwargs.get('status'))
                if kwargs.get('gen_type') is not None:
                    filter_list.append(cls.gen_type == kwargs.get('gen_type'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            ppt_base_info = db.session.query(cls).filter(*filter_list)
            
            count = ppt_base_info.count()
            pages = math.ceil(count / size)
            ppt_base_info = ppt_base_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(ppt_base_info)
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
            filter_list = [cls.is_deleted == 0]
            if kwargs.get('ppt_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('ppt_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.ppt_id == primary_key)
                filter_list.append(or_(*primary_key_list))
                
            else:
                if kwargs.get('chat_root_id'):
                    filter_list.append(cls.chat_root_id == kwargs.get('chat_root_id'))
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))
                if kwargs.get('title'):
                    filter_list.append(cls.title == kwargs.get('title'))
                if kwargs.get('ppt_location'):
                    filter_list.append(cls.ppt_location == kwargs.get('ppt_location'))
                if kwargs.get('doc_location'):
                    filter_list.append(cls.doc_location == kwargs.get('doc_location'))
                if kwargs.get('status') is not None:
                    filter_list.append(cls.status == kwargs.get('status'))
                if kwargs.get('gen_type') is not None:
                    filter_list.append(cls.gen_type == kwargs.get('gen_type'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                
            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'ppt_id': []
            }
            for query_model in res.all():
                results['ppt_id'].append(query_model.ppt_id)

            res.update({'is_deleted': 1})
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
            
            
            filter_list = [cls.is_deleted == 0]
            filter_list.append(cls.ppt_id == kwargs.get('ppt_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'ppt_id': res.first().ppt_id,
                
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
        param_list = kwargs.get('PptBaseList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            ppt_id = GenerateID.create_random_id()
            
            model = PptBase(
                ppt_id=ppt_id,
                chat_root_id=param_dict.get('chat_root_id'),
                user_id=param_dict.get('user_id'),
                title=param_dict.get('title'),
                ppt_location=param_dict.get('ppt_location'),
                doc_location=param_dict.get('doc_location'),
                status=param_dict.get('status'),
                gen_type=param_dict.get('gen_type'),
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
                added_record['ppt_id'] = model.ppt_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
