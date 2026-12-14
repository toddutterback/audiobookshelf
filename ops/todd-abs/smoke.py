import json
import os
import sys
import urllib.request

base = sys.argv[1]

def request(route, *, token=None, payload=None, method=None, headers=None):
    request_headers = dict(headers or {})
    if token:
        request_headers['Authorization'] = 'Bearer ' + token
    if payload is not None:
        request_headers['Content-Type'] = 'application/json'
    return urllib.request.urlopen(urllib.request.Request(base + route, json.dumps(payload).encode() if payload is not None else None, request_headers, method=method), timeout=12)

auth = json.load(request('/login', payload={'username':'toddsmells','password':os.environ['ABS_STAGE_PASSWORD']}))
token = auth['user']['accessToken']
print('Staging account signed in successfully.')
collection = json.load(request('/api/collections/7e3f73b7-76ca-4665-9960-811a13d7d651', token=token))
assert collection['name'] == 'US Presidents' and collection['books']
progress = {record['libraryItemId']: record for record in auth['user']['mediaProgress']}
unfinished = [book for book in collection['books'] if not progress.get(book['id'], {}).get('isFinished')]
print(f'Collection and progress migrated: {len(unfinished)}/{len(collection["books"])} unfinished.')
book = next(book for book in unfinished if book['media'].get('tracks') and not book.get('isMissing') and not book.get('isInvalid'))
with request(f'/api/items/{book["id"]}/cover', token=token) as cover:
    assert cover.headers['Content-Type'].startswith('image/') and cover.read(64)
session = json.load(request(f'/api/items/{book["id"]}/play', token=token, payload={'forceDirectPlay':True,'mediaPlayer':'html5','deviceInfo':{'deviceId':'collections-staging-smoke'}}))
with request(session['audioTracks'][0]['contentUrl'], token=token, headers={'Range':'bytes=0-4095'}) as audio:
    assert audio.status==206 and len(audio.read())==4096
print('Cover served and a playback session returned a valid 4 KiB audio range.')
