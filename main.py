from __future__ import print_function
import os
import json
from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

SCOPES = ['https://www.googleapis.com/auth/drive'] # все возможности

def get_service():
    creds = None

    # Если токен уже есть — читаем как объект Credentials
    if os.path.exists('token.json'):
        from google.oauth2.credentials import Credentials
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)

    # Если токена нет или он просрочен
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)

        # сохраняем обратно в файл
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('drive', 'v3', credentials=creds)


# --- ФУНКЦИЯ ДЛЯ ИЗМЕНЕНИЯ modifiedTime ---
def change_modified_time(service, file_id, new_time_str):
    body = {
        "modifiedTime": new_time_str
    }

    updated = service.files().update(
        fileId=file_id,
        body=body,
        fields="id, modifiedTime"
    ).execute()

    print("Время изменено:", updated["modifiedTime"])


# ---------------- MAIN --------------------
def main():
    service = get_service()
    print("Google Drive API готов!")

    # Пример: список файлов
    results = service.files().list(pageSize=10, fields="files(id, name)").execute()
    items = results.get('files', [])
    print("Файлы:")
    for f in items:
        print(f"{f['name']} — {f['id']}")

    # # --- ВАЖНО: ВЫЗЫВАЕМ ИЗМЕНЕНИЕ ДАТЫ ---
    # file_id = "id_файла_для_редактирования"
    # new_time = "2025-11-20T6:08:00Z" # время в формате UTC (МСК -3)

    # change_modified_time(service, file_id, new_time)

if __name__ == '__main__':
    main()