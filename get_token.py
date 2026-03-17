import json, requests, pickle, time

creds = json.load(open('oauth_credentials.json'))
c = creds.get('installed') or creds.get('web')
CLIENT_ID = c['client_id']
CLIENT_SECRET = c['client_secret']

# Bước 1: Lấy device code
r = requests.post('https://oauth2.googleapis.com/device/code', data={
    'client_id': CLIENT_ID,
    'scope': 'https://www.googleapis.com/auth/drive.file'
})
data = r.json()
print(f"\n{'='*50}")
print(f"Vào URL này: {data['verification_url']}")
print(f"Nhập code: {data['user_code']}")
print(f"{'='*50}\n")
input("Sau khi xác nhận xong → nhấn Enter...")

# Bước 2: Lấy token
r2 = requests.post('https://oauth2.googleapis.com/token', data={
    'client_id': CLIENT_ID,
    'client_secret': CLIENT_SECRET,
    'device_code': data['device_code'],
    'grant_type': 'urn:ietf:params:oauth:grant-type:device_code'
})
token = r2.json()
if 'access_token' in token:
    with open('token.json','w') as f:
        json.dump(token, f)
    print("✅ Token đã lưu vào token.json!")
else:
    print(f"❌ Lỗi: {token}")
