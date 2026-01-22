from celery import shared_task
from tariffs.utils import expire_old_subscriptions

@shared_task
def auto_expire_subscriptions():
    '''Har soat vaqti o'tgan obunalarni expired qilish'''
    count = expire_old_subscriptions()
    return f'{count} ta obuna expired qilindi'

