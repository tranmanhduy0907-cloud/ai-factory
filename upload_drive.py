import os, sys
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SA_FILE = "credentials.json"
SCOPES = ['https://www.googleapis.com/auth/drive']
FOLDER_NAME = "TONY THU GIAN - Videos"

def get_service():
    creds = service_account.Credentials.from_service_account_file(SA_FILE, scopes=SCOPES)
    return build('drive','v3',credentials=creds)

def get_or_create_folder(service, name):
    results = service.files().list(
        q=f"name='{name}' and mimeType='application/vnd.google-apps.folder' and trashed=false",
        fields="files(id,name)"
    ).execute()
    files = results.get('files',[])
    if files:
        return files[0]['id']
    folder = service.files().create(
        body={"name":name,"mimeType":"application/vnd.google-apps.folder"},
        fields="id"
    ).execute()
    print(f"✅ Tạo thư mục: {name}")
    return folder['id']

def upload(file_path):
    service = get_service()
    folder_id = get_or_create_folder(service, FOLDER_NAME)
    name = os.path.basename(file_path)
    size_mb = os.path.getsize(file_path)/1024/1024
    print(f"Uploading {name} ({size_mb:.1f}MB)...")
    media = MediaFileUpload(file_path, mimetype='video/mp4', resumable=True, chunksize=5*1024*1024)
    request = service.files().create(
        body={"name":name,"parents":[folder_id]},
        media_body=media,
        fields='id,webViewLink'
    )
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  {int(status.progress()*100)}%...", end='\r')
    link = response.get('webViewLink','')
    print(f"\n✅ Done! {name}")
    print(f"🔗 Link: {link}")
    return link

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python3 upload_drive.py <video_file>")
        sys.exit(1)
    upload(sys.argv[1])
