"""Download only official dataset endpoints; never request evaluated URLs."""
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
import requests

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/external/v4_fresh'


def main():
    OUT.mkdir(parents=True,exist_ok=True)
    for label,url in [('openphish','https://openphish.com/feed.txt'),
                      ('iscx_official_index','https://cicresearch.ca/CICDataset/ISCX-URL-2016/')]:
        r=requests.get(url,timeout=60)
        info={'requested_url':url,'resolved_url':r.url,'status':r.status_code,
              'download_utc':datetime.now(timezone.utc).isoformat(),
              'content_type':r.headers.get('Content-Type'),'sha256':hashlib.sha256(r.content).hexdigest(),
              'bytes':len(r.content),'redirects':[{'status':q.status_code,'url':q.url} for q in r.history]}
        path=OUT/('openphish_community_feed.txt' if label=='openphish' else 'iscx_official_index.html')
        assert not path.exists(),'Never overwrite the preserved source snapshot'
        path.write_bytes(r.content)
        (OUT/(label+'_provenance.json')).write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')
        print(json.dumps(info))
        if label=='iscx_official_index':
            print('official links:',re.findall(r'(?:href|action)=[\"\']([^\"\']+)',r.text))
            print('official scripts:',re.findall(r'<script[^>]*src=[\"\']([^\"\']+)',r.text))


if __name__=='__main__':main()
