#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.document import Document
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings


class DocumentController(Document):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        doc_id = GenerateID.create_random_id()
        
        try:
            model = Document(
                doc_id=doc_id,
                doc_name=kwargs.get('doc_name'),
                doc_location=kwargs.get('doc_location'),
                user_id=kwargs.get('user_id'),
                ppt_id=kwargs.get('ppt_id'),
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'doc_id': model.doc_id,
                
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
            if kwargs.get('doc_id'):
                filter_list.append(cls.doc_id == kwargs['doc_id'])
            else:
                if kwargs.get('doc_location'):
                    filter_list.append(cls.doc_location == kwargs.get('doc_location'))
                if kwargs.get('ppt_id'):
                    filter_list.append(cls.ppt_id == kwargs.get('ppt_id'))
                if kwargs.get('user_id'):
                    filter_list.append(cls.user_id == kwargs.get('user_id'))
                if kwargs.get('doc_name'):
                    filter_list.append(cls.doc_name == kwargs.get('doc_name'))

                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            document_info = db.session.query(cls).filter(*filter_list)
            
            count = document_info.count()
            pages = math.ceil(count / size)
            document_info = document_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(document_info)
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
            if kwargs.get('doc_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('doc_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.doc_id == primary_key)
                filter_list.append(or_(*primary_key_list))
                
            else:
                if kwargs.get('ppt_id'):
                    filter_list.append(cls.ppt_id == kwargs.get('ppt_id'))
                
            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'doc_id': []
            }
            for query_model in res.all():
                results['doc_id'].append(query_model.doc_id)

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
            filter_list.append(cls.doc_id == kwargs.get('doc_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'doc_id': res.first().doc_id,
                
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
        param_list = kwargs.get('DocumentList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            doc_id = GenerateID.create_random_id()
            
            model = Document(
                doc_id=doc_id,
                doc_name=param_dict.get('doc_name'),
                doc_location=param_dict.get('doc_location'),
                user_id=param_dict.get('user_id'),
                ppt_id=param_dict.get('ppt_id'),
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
                added_record['doc_id'] = model.doc_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
