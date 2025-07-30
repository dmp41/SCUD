import requests

API_URL = "https://api.exolve.ru/messaging/v1/SendSMS"  # Проверьте актуальный URL в документации Exolve
API_KEY = 'Bearer eyJhbGciOiJSUzI1NiIsInR5cCIgOiAiSldUIiwia2l' \
              'kIiA6ICJRV05sMENiTXY1SHZSV29CVUpkWjVNQURXSFVDS0NWODRlNGM' \
              'zbEQtVHA0In0.eyJleHAiOjIwNTM3NTMxNjMsImlhdCI6MTczODM5MzE2My' \
              'wianRpIjoiOWIxNGYzN2ItOTI2NC00NTVjLTgwNWUtZmI3ZWYyN2IwODkzIiwiaX' \
              'NzIjoiaHR0cHM6Ly9zc28uZXhvbHZlLnJ1L3JlYWxtcy9FeG9sdmUiLCJhdWQiOiJhY' \
              '2NvdW50Iiwic3ViIjoiZWIxNTI4Y2EtNWYyMy00ZDNmLTg5YjUtNjNkNTJmMjg2Zjk3I' \
              'iwidHlwIjoiQmVhcmVyIiwiYXpwIjoiZTMwZTU0YmUtODhiNS00NjJkLWE5ODQtNjhiMWJj' \
              'NjFmYmU1Iiwic2Vzc2lvbl9zdGF0ZSI6IjRhYmExYmI1LTdhMzktNDU5Yi1iM2I1LWJhYWI3YjFmN' \
              'WZkNyIsImFjciI6IjEiLCJyZWFsbV9hY2Nlc3MiOnsicm9sZXMiOlsiZGVmYXVsdC1yb2xlcy1leG9sd' \
              'mUiLCJvZmZsaW5lX2FjY2VzcyIsInVtYV9hdXRob3JpemF0aW9uIl19LCJyZXNvdXJjZV9hY2Nlc3MiOnsiY' \
              'WNjb3VudCI6eyJyb2xlcyI6WyJtYW5hZ2UtYWNjb3VudCIsIm1hbmFnZS1hY2NvdW50LWxpbmtzIiwidmlldy1wc' \
              'm9maWxlIl19fSwic2NvcGUiOiJleG9sdmVfYXBwIHByb2ZpbGUgZW1haWwiLCJzaWQiOiI0YWJhMWJiNS03YTM5LTQ1O' \
              'WItYjNiNS1iYWFiN2IxZjVmZDciLCJ1c2VyX3V1aWQiOiI2OTkwNTk5YS02YzZiLTQ2MjUtYTJkNy1iM2VkYWU4NmU1YTUiLCJ' \
              'lbWFpbF92ZXJpZmllZCI6ZmFsc2UsImNsaWVudEhvc3QiOiIxNzIuMTYuMTYxLjE5IiwiY2xpZW50SWQiOiJlMzBlNTRiZS04OGI' \
              '1LTQ2MmQtYTk4NC02OGIxYmM2MWZiZTUiLCJhcGlfa2V5Ijp0cnVlLCJhcGlmb25pY2Ffc2lkIjoiZTMwZTU0YmUtODhiN' \
              'S00NjJkLWE5ODQtNjhiMWJjNjFmYmU1IiwiYmlsbGluZ19udW1iZXIiOiIxMjc5OTgxIiwiYXBpZm9uaWNhX3Rv' \
              'a2VuIjoiYXV0MTZiODZhMDYtOGYyNS00NDAyLWJkZGUtNGYyMzE0ZTdjOTNmIiwicHJlZmVycmVkX3VzZXJuYW1' \
              'lIjoic2VydmljZS1hY2NvdW50LWUzMGU1NGJlLTg4YjUtNDYyZC1hOTg0LTY4YjFiYzYxZmJlNSIsImN1c3RvbW' \
              'VyX2lkIjoiODYwNDYiLCJjbGllbnRBZGRyZXNzIjoiMTcyLjE2LjE2MS4xOSJ9.Q-77SCBmESSUN0sgLJHjlYhf' \
              '3uFP07V4KGNvRVLdev3QbsIyPFLy2cZqRADC0cfcF40cA5dC51jVbnIi4EJmLWxedXSkgCSvhJZIlNAQx_S5pVv' \
              '4bvajR06d9OEIGpbTOGJZbE-k_nvDd2wCT4NpktL5Zi_4HCJIa4F_aKwQoFrUR_g_vDmfqhIv04mAtsLpQz6Gwvm' \
              'vBOLP-o45Bu1fXkpbx3o5xxFGDQ03TttgfqRu8s8ncPNl7r0RAtRDNGEeqNFqdOTuRFz0WTiRo1Z3PkUbgVhkVZZYa' \
              'UADmR_Ws6xDXpughGGlecDKq8wzxeQwEOkF0zg5YYuQQbLHZSDMdQ'

headers = {
    "Authorization": API_KEY,  # Токен должен быть в заголовке
    "Content-Type": "application/json"
}

def send_sms(phone_number, message):

    payload = {

        "number": "79635613045",  # Ваш виртуальный номер Exolve
        "destination": phone_number,
        "text": message,

    }
    response = requests.post(API_URL, json=payload, headers=headers)
    return response.json()

print(send_sms("79134067993", "1234#ON#"))