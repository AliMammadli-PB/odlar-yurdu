# şəkil ünvanları: ids -> url (token fayldan)
import os,json,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
TOK=open(os.environ['MLY_TOK']).read().strip() if 'MLY_TOK' in os.environ else ''
def one(ids,F='id,thumb_1024_url'):
    q=urllib.parse.urlencode(dict(access_token=TOK,ids=','.join(ids),fields=F))
    for n in range(4):
        try:return json.load(urllib.request.urlopen(urllib.request.Request('https://graph.mapillary.com/?'+q,headers={'User-Agent':'map-client/1.0'}),timeout=30))
        except Exception as e:x=str(getattr(e,'code',e))[:60]
    return {'_err':x}
