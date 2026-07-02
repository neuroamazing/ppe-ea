#!/usr/bin/env python
# -*- coding:utf-8 -*-

import datetime
import math
import json

from sqlalchemy import or_

from app import db
from models.verify_mail import VerifyMail
from utils import commons
from utils.response_code import RET, error_map_EN
from utils.loggings import loggings


class VerifyMailController(VerifyMail):

    # add
    @classmethod
    def add(cls, **kwargs):
        from utils.generate_id import GenerateID
        mail_verify_id = GenerateID.create_random_id()
        
        try:
            model = VerifyMail(
                mail_verify_id=mail_verify_id,
                mail_verify_code=kwargs.get('mail_verify_code'),
                mail=kwargs.get('mail'),
                create_time=kwargs.get('create_time'),
                
            )
            db.session.add(model)
            db.session.commit()
            results = {
                'add_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'mail_verify_id': model.mail_verify_id,
                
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
            if kwargs.get('mail_verify_id'):
                filter_list.append(cls.mail_verify_id == kwargs['mail_verify_id'])
            else:
                if kwargs.get('mail_verify_code'):
                    filter_list.append(cls.mail_verify_code == kwargs.get('mail_verify_code'))
                if kwargs.get('mail'):
                    filter_list.append(cls.mail == kwargs.get('mail'))
                if kwargs.get('create_time'):
                    filter_list.append(cls.create_time == kwargs.get('create_time'))
                

            page = int(kwargs.get('Page', 1))
            size = int(kwargs.get('Size', 10))
            
            verify_mail_info = db.session.query(cls).filter(*filter_list)
            
            count = verify_mail_info.count()
            pages = math.ceil(count / size)
            verify_mail_info = verify_mail_info.limit(size).offset((page - 1) * size).all()
   
            results = commons.query_to_dict(verify_mail_info)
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
            if kwargs.get('mail_verify_id'):
                primary_key_list = []
                for primary_key in str(kwargs.get('mail_verify_id')).replace(' ', '').split(','):
                    primary_key_list.append(cls.mail_verify_id == primary_key)
                filter_list.append(or_(*primary_key_list))

            res = db.session.query(cls).filter(*filter_list).with_for_update()

            results = {
                'delete_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'mail_verify_id': []
            }
            for query_model in res.all():
                results['mail_verify_id'].append(query_model.mail_verify_id)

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
            
            
            filter_list = [cls.is_deleted == 0]
            filter_list.append(cls.mail_verify_id == kwargs.get('mail_verify_id'))
            
            res = db.session.query(cls).filter(*filter_list).with_for_update()
            if res.first():
                results = {
                    'update_time': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    'mail_verify_id': res.first().mail_verify_id,
                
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
        param_list = kwargs.get('VerifyMailList')
        model_list = []
        for param_dict in param_list:
            from utils.generate_id import GenerateID
            mail_verify_id = GenerateID.create_random_id()
            
            model = VerifyMail(
                mail_verify_id=mail_verify_id,
                mail_verify_code=param_dict.get('mail_verify_code'),
                mail=param_dict.get('mail'),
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
                added_record['mail_verify_id'] = model.mail_verify_id
                
                results['added_records'].append(added_record)
                
            return {'code': RET.OK, 'message': error_map_EN[RET.OK], 'data': results}
            
        except Exception as e:
            db.session.rollback()
            loggings.exception(1, e)
            return {'code': RET.DBERR, 'message': error_map_EN[RET.DBERR], 'data': {'error': str(e)}}
        finally:
            db.session.close()
